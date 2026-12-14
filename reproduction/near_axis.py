"""Rational checks for the rescaled sixth point, Appendix B, test 684."""
from fractions import Fraction as F


def certify():
    radii = [1285,1346,1371,1364,1327,1262,1167,1042,884,692,458,176,14]
    knots = [F(i,4) for i in range(12)] + [F(23,8)]
    def upper(z, h, tilted):
        # An additional leaf is one comparison from the root.
        target = F(103,1000) if tilted else F(931625,1000000)
        rhs = 2*target + F(95,100)*z - F(35,100)*h
        square = F(121,100)*(z*z+h*h)
        assert rhs >= 0 and square <= rhs*rhs
        if tilted:
            assert square < rhs*rhs
        # The path itself, including both endpoints.
        for j in range(7):
            b = F(6-j,6)
            rhs = ((F(1,3) if tilted else F(1))
                   + (F(95,100)*b + 1-b)*z - F(35,100)*b*h)
            square = F(j*(6-j),6)*F(21,100)*(z*z+h*h)
            assert rhs > 0 and square < rhs*rhs, (z,h,j)
    for z,r in zip(knots,radii,strict=True):
        for h in (F(0),F(r,1000)):
            upper(z,h,False)
    upper(F(1),F(13,100),True)
    print("PASS 13 disks, centres and rims, one tilted query, seven path positions and extra root leaves")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    certify()
