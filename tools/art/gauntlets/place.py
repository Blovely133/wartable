"""Where everything lies: the drawings and the finished gauntlets in the art data, all that comes in between in a folder of its own"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.path.append(os.path.dirname(HERE)); import paths
ART, DRAWN, BONES, HANDS = paths.ART, paths.DATA+'/gen/skeleton/', paths.DATA+'/gen/bones/', paths.SITE+'/assets/fx/hands.bin.gz'; WORK = paths.TMP+'/gauntlets'; os.makedirs(WORK, exist_ok=True); os.makedirs(BONES, exist_ok=True); os.chdir(WORK)
