#!/usr/bin/env python3

#
# Time-stamp: <2026/12/05 12:30:19 (UT+08:00) daisuke>
#

# importing numpy module
import numpy

# importing astropy module
import astropy.io.votable

# main function
def main ():
    # VOTable file name
    file_votable = "m4.vot.gz"

    # output file name
    file_output = 'm4.list'

    # reading VOTable
    data_vot = astropy.io.votable.parse_single_table (file_votable)

    # printing data type
    print (f'data type of "data_vot" = {type (data_vot)}')

    # converting VOTable data into Astropy table
    table = data_vot.to_table ()

    # printing data type
    print (f'data type of "table"    = {type (table)}')

    # printing column information of data read from VOTable file
    print (f'columns of Gaia data:')
    for column in table.columns:
        print (f'  {column}')

# executing main function
if (__name__ == '__main__'):
    main ()
