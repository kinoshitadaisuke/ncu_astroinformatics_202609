#!/usr/bin/env python3

#
# Time-stamp: <2026/12/06 18:47:57 (UT+08:00) daisuke>
#

# importing argparse module
import argparse

# importing astropy module
import astropy.units
import astropy.coordinates

# importing astroquery module
import astroquery.simbad

# main function
def main ():
    # units
    u_ha  = astropy.units.hourangle
    u_deg = astropy.units.deg

    # construction of parser object for argparse
    descr  = 'name resloving using Simbad'
    parser = argparse.ArgumentParser (description=descr)

    # adding arguments
    parser.add_argument ('target', type=str, nargs='+', help='target name')

    # command-line arguments analysis
    args = parser.parse_args ()

    # list of target object names
    list_target = args.target

    # processing for each target
    for target in list_target:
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

# executing main function
if (__name__ == '__main__'):
    main ()
