# -*- coding: utf-8 -*-
import unittest
from controllers.ode_controller import ODEController
from models.ode_models import ODERequest


class TestODESolvers(unittest.TestCase):
    def setUp(self):
        self.controller = ODEController()

    def test_separable_and_implicit_multiplication(self):
        # Prueba multiplicación implícita '2x' y potencia '^'
        req = ODERequest("1. Variables separables", "2x", "y", "x", "y", 0.0, 1.0, 2.0, "0.5, 2")
        res = self.controller.solve(req)
        self.assertTrue(res.success)
        self.assertTrue(res.verification_ok)
        self.assertIsNotNone(res.numerical)
        self.assertGreater(res.numerical.precision_pct, 99.9)
        self.assertEqual(len(res.numerical.family_curves), 2)

    def test_linear_first_order(self):
        req = ODERequest("2. Ecuación lineal", "2*x", "x", "x", "y", 0.0, 1.0, 3.0)
        res = self.controller.solve(req)
        self.assertTrue(res.success)
        self.assertTrue(res.verification_ok)
        self.assertIsNotNone(res.particular_expr)
        self.assertLess(res.numerical.max_error, 1e-4)

    def test_integrating_factor_only(self):
        req = ODERequest("3. Factor integrante μ(x)", "3/x", "", "x", "y", 1.0, 1.0, 5.0)
        res = self.controller.solve(req)
        self.assertTrue(res.success)
        self.assertIsNone(res.dydx_expr)
        self.assertIn("x**3", str(res.general_solution))

    def test_exact_ode(self):
        req = ODERequest("4. Ecuación exacta", "2*x*y", "x**2 - 1", "x", "y", 2.0, 2.0, 5.0)
        res = self.controller.solve(req)
        self.assertTrue(res.success)
        self.assertTrue(res.verification_ok)
        self.assertIsNotNone(res.numerical)

    def test_non_exact_mu_x(self):
        req = ODERequest("5. Ecuación no exacta", "3*x*y + y**2", "x**2 + x*y", "x", "y", 1.0, 2.0, 5.0)
        res = self.controller.solve(req)
        self.assertTrue(res.success)
        self.assertTrue(res.verification_ok)
        self.assertIsNotNone(res.numerical)

    def test_non_exact_mu_y(self):
        req = ODERequest("5. Ecuación no exacta", "y", "2*x - y*exp(y)", "x", "y", 1.0, 1.0, 3.0)
        res = self.controller.solve(req)
        self.assertTrue(res.success)
        self.assertTrue(res.verification_ok)
        self.assertIsNotNone(res.numerical)

    def test_logistic_model_and_point_evaluation(self):
        req = ODERequest("6. Modelo Logístico (dP/dt)", "0.8", "50", "t", "P", 0.0, 20.0, 6.0, "5, 35, 70")
        res = self.controller.solve(req)
        self.assertTrue(res.success)
        self.assertTrue(res.verification_ok)
        self.assertGreater(res.numerical.precision_pct, 99.9)
        y_at_3, _ = self.controller.evaluate_at_point(3.0)
        self.assertGreater(y_at_3, 20.0)
        self.assertLess(y_at_3, 50.0)

    def test_reserved_symbol_N_and_zero_division_protection(self):
        req_ok = ODERequest("1. Variables separables", "1", "N", "t", "N", 0.0, 2.0, 2.0)
        res_ok = self.controller.solve(req_ok)
        self.assertTrue(res_ok.success)

        # Singularidad controlada (división por cero en x0=0) no rompe la app
        req_sing = ODERequest("2. Ecuación lineal", "1/x", "2", "x", "y", 0.0, 1.0, 3.0)
        res_sing = self.controller.solve(req_sing)
        self.assertTrue(res_sing.success)
        self.assertIsNone(res_sing.numerical)


if __name__ == "__main__":
    unittest.main()
