from ipaddress import ip_network

from shared import require, rows, run, whole, words


def check(data):
    """Review unrestricted EC2 ingress to SSH or RDP."""
    for i, group in enumerate(rows(data["SecurityGroups"]), 1):
        for j, rule in enumerate(rows(group["IpPermissions"], empty=True), 1):
            proto = words(rule["IpProtocol"])
            if proto not in ("-1", "tcp", "6", "udp", "17"):
                continue
            start, end = (
                (0, 65535)
                if proto in ("-1", "6", "17")
                else (whole(rule["FromPort"]), whole(rule["ToPort"]))
            )
            require(start <= end <= 65535)
            for ranges, key in (("IpRanges", "CidrIp"), ("Ipv6Ranges", "CidrIpv6")):
                for block in rows(rule.get(ranges, []), empty=True):
                    net = ip_network(words(block[key]))
                    if net.prefixlen == 0:
                        for port in (22, 3389):
                            if start <= port <= end:
                                yield f"Group {i} rule {j} allows IPv{net.version} default route to port {port}"


if __name__ == "__main__":
    run(check)
