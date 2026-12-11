#!/usr/bin/env python3

#
# Time-stamp: <2026/12/11 12:19:47 (UT+08:00) daisuke>
#

# importing argparse
import argparse

# importing astropy module
import astropy.units
import astropy.coordinates
import astropy.table

# importing astroquery module
import astroquery.simbad
import astroquery.gaia

# importing ssl module
import ssl

# importing os module
import os

# importing time module
import time

# main function
def main ():
    # PID
    pid = os.getpid ()

    # allow insecure downloading
    ssl._create_default_https_context = ssl._create_unverified_context

    # settings for Gaia query
    astroquery.gaia.Gaia.MAIN_GAIA_TABLE = "gaiadr3.gaia_source"
    astroquery.gaia.Gaia.ROW_LIMIT       = -1

    # construction of parser object for argparse
    descr  = 'Gaia DR3 Catalogue downloading'
    parser = argparse.ArgumentParser (description=descr)

    # adding arguments
    parser.add_argument ('-t', '--target', help='target name')
    parser.add_argument ('-o', '--output', help='output file name')
    parser.add_argument ('-r', '--radius', type=float, \
                         help='radius of search in arcmin')
    parser.add_argument ('-u', '--username', default='', \
                         help='user name for ESA/Cosmos system')
    parser.add_argument ('-p', '--password', default='', \
                         help='password for ESA/Cosmos system')

    # command-line argument analysis
    args = parser.parse_args ()

    # parameters
    target        = args.target
    file_output   = args.output
    radius_arcmin = args.radius
    radius_deg    = radius_arcmin / 60.0
    myusername    = args.username
    mypassword    = args.password

    # units
    u_deg    = astropy.units.deg
    u_ha     = astropy.units.hourangle
    u_arcmin = astropy.units.arcmin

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
    obj_ra  = query_result['ra'][0]
    obj_dec = query_result['dec'][0]

    # using skycoord of astropy
    coord = astropy.coordinates.SkyCoord (obj_ra, obj_dec, frame='icrs', unit=u_deg)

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

    # making an empty list for storing data
    list_stars = []
    
    # list for magnitudes
    list_mag = [0.0, 10.0, 15.0, 20.0, 25.0, 30.0] 

    # login to Gaia Archive system
    if (myusername != ''):
        try:
            astroquery.gaia.Gaia.login (user=myusername, password=mypassword)
        except:
            print (f'WARNING: login to Gaia Archive failed.')

    # fetching Gaia DR3 data
    for i in range (len (list_mag) - 1):
        # temporary file
        file_tmp = f'/tmp/gaia_dr3_{pid}_{i:03d}.vot.gz'
        
        # magnitude range
        mag_min = list_mag[i]
        mag_max = list_mag[i+1]
    
        # command for database query
        table    = f"gaiadr3.gaia_source"
        field    = f"*"
        point    = f"POINT({ra_deg:8.4f},{dec_deg:8.4f})"
        circle   = f"CIRCLE(ra,dec,{radius_deg})"
        mag_cond = f"phot_g_mean_mag >= {mag_min} AND phot_g_mean_mag < {mag_max}"
        query    = f"SELECT {field} from {table} WHERE 1=CONTAINS({point},{circle}) AND {mag_cond};"

        # printing SQL query for Gaia database
        print (f"SQL query for Gaia database:")
        print (f" {query}")

        # sending a job to Gaia database
        job = astroquery.gaia.Gaia.launch_job_async (query, dump_to_file=True, \
                                                     output_format="votable_gzip", \
                                                     output_file=file_tmp, \
                                                     verbose=True)

        # printing query to Gaia database
        print (job)

        # getting results
        results = job.get_results ()

        # printing results
        print (results)

        # appending data to the list
        if (len (results) > 0):
            list_stars.append (results)

    # combining all the downloaded data and making a single VOTable file
    merged = astropy.table.vstack (list_stars, metadata_conflicts="silent")
    merged.write (file_output, format="votable", overwrite=True)

# executing main function
if (__name__ == '__main__'):
    main ()
