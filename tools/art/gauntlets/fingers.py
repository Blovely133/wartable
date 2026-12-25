"""The bones of a gauntlet in hand space: u along the fingers, v out of the back of the hand, w towards the thumb, the wrist in the origin. left = (u, v, w), right = (-u, v, w)"""
from shapes import *
rot = lambda ax, a: (lambda k, c, s: np.eye(3)*c+(1-c)*np.outer(k, k)+s*A([0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]))(unit(A(*ax)), np.cos(np.radians(a)), np.sin(np.radians(a)))
# thumb, index, middle, ring, little: knuckle, middle joint, tip, half width, half thickness at the knuckle and at the tip
def ray(k, deg, L1, L2, sink=0.): d = rot((0, 1, 0), -deg)@A(1, 0, 0); m = A(*k)+d*L1; e = rot(np.cross(d, (0, 1, 0)), -sink)@d; return A(*k), m, m+e*L2
FING = [(A(.078, -.006, .104), A(.150, -.016, .172), A(.232, -.024, .226), .037, .034, .028, .025),
        (*ray((.214, .004, .087), 7, .096, .108, 9), .033, .032, .026, .024), (*ray((.224, .008, .016), 1.5, .103, .115, 8), .034, .033, .027, .025),
        (*ray((.213, .005, -.053), -5, .095, .106, 9), .032, .031, .025, .023), (*ray((.192, -.002, -.114), -12, .076, .088, 11), .028, .027, .021, .020)]
UP = A(0, 1, 0)
def finger_up(i): return UP if i else unit(A(-.30, .60, .74))
