// fnNetworkZone. Labels an IPv4 address Internal (RFC 1918 or loopback), External, or Unknown.
(ip as nullable text) as text =>
let
    parts = if ip = null then {} else Text.Split(ip, "."),
    nums = List.Transform(parts, each try Number.FromText(_) otherwise -1),
    valid = List.Count(nums) = 4 and List.AllTrue(List.Transform(nums, each _ >= 0 and _ <= 255)),
    a = if valid then nums{0} else -1,
    b = if valid then nums{1} else -1,
    zone =
        if not valid then "Unknown"
        else if a = 10 or a = 127 or (a = 172 and b >= 16 and b <= 31) or (a = 192 and b = 168) then "Internal"
        else "External"
in
    zone
