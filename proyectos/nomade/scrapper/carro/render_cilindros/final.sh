(ve/bin/python escena.py atras 80 48; echo A) & (ve/bin/python escena.py general 80 48; echo G) &
(ve/bin/python escena.py lado 75 40 602.9 l1; echo 1; ve/bin/python escena.py lado 75 40 664.1 l2; echo 2) & wait; echo FIN
