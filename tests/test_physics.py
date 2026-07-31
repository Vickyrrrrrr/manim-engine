"""Unit tests for engine/physics domain mobjects."""
import unittest

from engine.physics import ChargeParticle, FreeBodyDiagram, InclinePlane, PVDiagram, PistonGas


class TestPhysicsMobjects(unittest.TestCase):

    def test_mechanics_mobjects(self):
        fbd = FreeBodyDiagram(mass=2.5)
        self.assertGreater(len(fbd.submobjects), 0)

        ramp = InclinePlane(angle_deg=45.0)
        self.assertGreater(len(ramp.submobjects), 0)

    def test_thermo_mobjects(self):
        pv = PVDiagram()
        self.assertGreater(len(pv.submobjects), 0)
        pv.add_isotherm(k=3.0)

        piston = PistonGas(num_particles=10)
        self.assertGreater(len(piston.submobjects), 0)

    def test_electromagnet_mobjects(self):
        pos_charge = ChargeParticle(charge=1.0)
        self.assertGreater(len(pos_charge.submobjects), 0)

        neg_charge = ChargeParticle(charge=-1.0)
        self.assertGreater(len(neg_charge.submobjects), 0)


if __name__ == "__main__":
    unittest.main()
