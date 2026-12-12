import unittest
from automation.validate_fabric import (
    established_peers,
    forwarding_paths,
    remote_vteps
)


class FabricParserTests(unittest.TestCase):

    def test_established_evpn_peer(self):
        output = (
            "10.200.1.1 4 65000 35 36 0 "
            "0 0 00:02:43 4 4 N/A"
        )
        self.assertEqual(
            established_peers(output),
            {"10.200.1.1"}
        )

    def test_inactive_evpn_peer(self):
        output = (
            "10.200.1.1 4 65000 35 36 0 "
            "0 0 00:00:05 Active 0 N/A"
        )
        self.assertEqual(
            established_peers(output), set()
        )

    def test_healthy_ecmp(self):
        output = (
            "10.255.2.13 proto bgp metric 20\n"
            "nexthop via 10.200.1.1 dev eth1 weight 1\n"
            "nexthop via 10.200.4.1 dev eth2 weight 1"
        )
        self.assertEqual(
            forwarding_paths(output),
            {"10.200.1.1", "10.200.4.1"}
        )

    def test_degraded_ecmp(self):
        output = (
            "10.255.2.13 via 10.200.4.1 "
            "dev eth2 proto bgp metric 20"
        )
        self.assertEqual(
            forwarding_paths(output),
            {"10.200.4.1"}
        )

    def test_missing_route(self):
        self.assertEqual(
            forwarding_paths(""), set()
        )

    def test_remote_mac_forwarding(self):
        output = (
            "22:42:67:86:88:93 dst 10.255.2.13 "
            "self extern_learn\n"
            "ce:bd:5e:7b:9f:73 dst 10.255.2.12 "
            "self extern_learn"
        )
        self.assertEqual(
            remote_vteps(output),
            {"10.255.2.12", "10.255.2.13"}
        )

    def test_ignore_flood_entries(self):
        output = (
            "00:00:00:00:00:00 dst 10.255.2.12 "
            "self permanent"
        )
        self.assertEqual(
            remote_vteps(output), set()
        )

    def test_empty_mac_table(self):
        self.assertEqual(
            remote_vteps(""), set()
        )

    def test_empty_bgp_summary(self):
        self.assertEqual(
            established_peers(""), set()
        )


if __name__ == "__main__":
    unittest.main()
