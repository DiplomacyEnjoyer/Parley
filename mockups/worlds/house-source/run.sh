P=/tmp/bl/bin/python; O=/tmp/bl/lib/python3.13/site-packages/oidn/lib.linux.x64
$P near.py bake 2048 192 ${1:-ABTXG} && LD_LIBRARY_PATH=$O $P dn.py && $P smooth.py && $P pack.py && echo alldone
