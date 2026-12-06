#!/usr/bin/env python3

#
# Time-stamp: <2026/12/06 18:42:23 (UT+08:00) daisuke>
#

# importing argparse module
import argparse

# importing astropy module
import astropy.units
import astropy.coordinates
import astropy.io.fits
import astropy.wcs
import astropy.visualization.mpl_normalize

# importing astroquery module
import astroquery.simbad
import astroquery.skyview

# importing matplotlib module
import matplotlib.figure
import matplotlib.backends.backend_agg

# importing ssl module
import ssl

# main function
def main ():
    # allow insecure downloading
    ssl._create_default_https_context = ssl._create_unverified_context

    # units
    u_ha  = astropy.units.hourangle
    u_deg = astropy.units.deg

    # list of surveys
    list_surveys = ['DSS2 Blue', 'DSS2 Red', 'DSS2 IR', \
                    'SDSSu', 'SDSSg', 'SDSSr', 'SDSSi', 'SDSSz']

    # cmap
    list_cmap = [
        'viridis', 'plasma', 'inferno', 'magma', 'cividis', 'gray', \
        'bone', 'pink', 'spring', 'summer', 'autumn', 'winter', \
        'cool', 'hot', 'copper', 'hsv', 'ocean', 'terrain', 'gnuplot', \
        'rainbow', 'turbo'
    ]

    # construction of parser object for argparse
    descr  = 'downloading DSS image and making a PNG file for a given target'
    parser = argparse.ArgumentParser (description=descr)

    # adding arguments
    parser.add_argument ('-t', '--target', help='target name')
    parser.add_argument ('-f', '--fov', type=float, help='field-of-view in arcmin')
    parser.add_argument ('-o', '--output', help='name of output file')
    parser.add_argument ('-n', '--name', help='name of the object')
    parser.add_argument ('-c', '--cmap', choices=list_cmap, default='gray', \
                         help='choice of cmap (default: gray)')
    parser.add_argument ('-s', '--survey', choices=list_surveys, \
                         default='DSS2 Red', help='choice of survey')
    parser.add_argument ('-r', '--resolution', type=float, default=225.0, \
                         help='resolution in DPI (default: 225)')

    # command-line argument analysis
    args = parser.parse_args ()

    # target object name, and other information
    target         = args.target
    fov_arcmin     = args.fov
    file_output    = args.output
    name           = args.name
    cmap           = args.cmap
    survey         = args.survey
    resolution_dpi = args.resolution

    # field-of-view
    fov_arcsec = fov_arcmin * 60.0
    fov_pixel  = int (fov_arcsec)

    # name resolver
    # list of simbad mirror servers
    list_simbad_servers = [ 'simbad.cds.unistra.fr', \
                            'simbad.harvard.edu', \
                            'simbad.idia.ac.za' ]
    query_result = None
    # trying simbad mirror servers
    for i in range ( len (list_simbad_servers) ):
        try:
            sim = astroquery.simbad.Simbad (simbad_server=list_simbad_servers[i])
            query_result = sim.query_object (target)
            if (query_result is not None):
                break
        except Exception as err:
            print (f'WARNING: {list_simbad_servers[i]} is not working...')
            print (f'WARNING: {err}')
    # if all the mirror servers are not working, then stopping the script
    if (query_result is None):
        print (f'ERROR: none of Simbad mirror servers is working.')
        sys.exit (1)
        
    # coordinate from Simbad
    ra  = query_result['ra'][0]
    dec = query_result['dec'][0]

    # using skycoord of astropy
    coord = astropy.coordinates.SkyCoord (ra, dec, frame='icrs', unit=u_deg)

    # coordinate in decimal degree
    ra_deg  = coord.ra.deg
    dec_deg = coord.dec.deg

    # coordinate in hms and dms format
    ra_hms  = coord.ra.to_string (u_ha)
    dec_dms = coord.dec.to_string (u_deg, alwayssign=True)

    # printing result
    print (f"target: {target}")
    print (f" RA  = {ra_hms:>20s} = {ra_deg:10.6f} deg")
    print (f" Dec = {dec_dms:>20s} = {dec_deg:+10.6f} deg")

    # clearing cache
    astroquery.skyview.SkyView.clear_cache ()

    # getting a list of images
    list_image = astroquery.skyview.SkyView.get_image_list (position=coord, \
                                                            survey=survey)

    # printing available images
    print (f"available images")
    print (f" {list_image}")

    # printing status
    print (f"now, downloading image...")

    # getting images
    images = astroquery.skyview.SkyView.get_images (position=coord, \
                                                    survey=survey, \
                                                    pixels=fov_pixel)

    # printing status
    print (f"finished downloading image!")

    # image
    image  = images[0]
    header = image[0].header
    wcs    = astropy.wcs.WCS (header)
    data   = image[0].data

    # printing image information
    print (image.info ())

    # making objects "fig", "canvas", and "ax"
    fig    = matplotlib.figure.Figure ()
    canvas = matplotlib.backends.backend_agg.FigureCanvasAgg (fig)
    ax     = fig.add_subplot (111, projection=wcs)

    # axes
    ax.set_title (name)
    ax.set_xlabel ('Right Ascension')
    ax.set_ylabel ('Declination')

    # plotting image
    norm = astropy.visualization.mpl_normalize.ImageNormalize \
        ( stretch=astropy.visualization.HistEqStretch (data) )
    im = ax.imshow (data, origin='lower', cmap=cmap, norm=norm)
    fig.colorbar (im)

    # saving file
    fig.savefig (file_output, dpi=resolution_dpi)

# executing main function
if (__name__ == '__main__'):
    main ()
