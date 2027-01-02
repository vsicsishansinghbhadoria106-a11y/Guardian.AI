import unittest
from unittest.mock import Mock
from crop_scan import routing, verification


class RoutingTests(unittest.TestCase):
    def test_route(self):
        e=Mock()
        for host in ("rice","unknown","cotton","maize"):
            self.assertFalse(routing.investigate(host,[object()],None,None,(),e).candidate)
        e.assert_not_called()
        row=dict(domain="plant",crop="potato",part="leaf",signs=["concentric rings","brown spots on leaves"],
                 appearance="possible disease",uncertainty="limited",damage="localized",candidates=[])
        e.names=["tomato/early blight","potato/early blight"]
        e.return_value=([.1,.9],[])
        self.assertEqual(routing.investigate("potato",[object()],row,None,(),e).candidate,"early blight")
        e.side_effect=[([.9,.1],[]),([.1,.9],[])]
        self.assertFalse(routing.investigate("potato",[1,2],row,None,(),e).candidate)
        for causes in [["tomato/early blight"],["potato/healthy"],["potato/late blight"],[]]:
            self.assertFalse(routing.reconcile("potato",row,None,causes).candidate)
        self.assertFalse(routing.reconcile("potato",row,None,["potato/early blight"],("leaf miner",)).candidate)
        self.assertFalse(routing.reconcile("potato",dict(row,signs=["brown spots on leaves"]),
                                           None,["potato/early blight"]).candidate)

    def test_mine_contradiction_requires_two_signs_and_clear_detail(self):
        signs=["winding trails on leaves","silvery mines"]
        row=dict(part="leaf",uncertainty="limited",signs=signs,
                 candidates=[dict(cause="leaf miner",against=["no clear mines"],support=signs)])
        detail=dict(surface="injured",focus="well resolved",pest="serpentine tunnels within leaf")
        self.assertTrue(verification.reconcile_mines("tomato",row,detail)["disputed_mine"])
        self.assertNotIn("disputed_mine",verification.reconcile_mines("tomato",dict(row,signs=signs[:1]),detail))
        self.assertNotIn("disputed_mine",verification.reconcile_mines("tomato",row,None))
        self.assertNotIn("disputed_mine",verification.reconcile_mines("rice",row,detail))
        self.assertEqual(row["candidates"][0]["against"],["no clear mines"])
        with self.assertRaises(ValueError):
            routing.uncertainty([.8,.9])
