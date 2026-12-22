import sys,importlib; from k56 import *
for x in open(AQ+'/lista.txt').read().split(): importlib.import_module(x)
if __name__=='__main__': fazer(sys.argv[1].split(',') if len(sys.argv)>1 else None)
