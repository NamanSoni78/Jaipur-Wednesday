import os
import subprocess

os.makedirs("/dev/shm/w21_cap_tmp", exist_ok=True)
os.makedirs("/dev/shm/w21_r2", exist_ok=True)

IDS = ",".join([
    # 19 incomplete / fixed cameras first
    "s01_c0_14_metro_viaduct",
    "s02_c0_14_ajmer_4l",
    "s03_c0_15_service_lane",
    "s08_c2_14_science_park",
    "s10_c2_15_sjs_highway",
    "s12_c3_14_kanvar_kanan",
    "s15_c3_15_ram_mandir_4l",
    "s18_c4_15_east_arterial",
    "i03_c4_14_bazaar_cross",
    "sky03_south_looking_north",
    "cu03_ground_material",
    "cu07_power_lines",
    "cu08_market_goods",
    "veh01_auto_corridor",
    "veh03_bazaar_mix",
    "p4d02_market_chai",
    "p4d03_market_textile",
    "v04_c0_14_highway_vehicles",
    "v05_c2_14_planetarium_plaza_ring",
    # 22 additional full-grid r2 verification cameras (total 41 x 3 = 123 frames -> 302 total)
    "s04_c0_16_colony_road",
    "s05_c1_14_shastri_perim",
    "s06_c1_15_mid_colony",
    "s07_c1_16_gayatri_approach",
    "s09_c2_14_waterworks_4l",
    "s11_c2_16_balaji_mandir",
    "s13_c3_14_park_walkway",
    "s14_c2_14_science_garden",
    "s16_c3_16_ram_mandir_s",
    "s17_c4_14_bazaar_street",
    "s19_c4_16_se_bazaar",
    "i01_c2_15_ram_chowk",
    "i02_c3_15_slope_junc",
    "r01_c2_15_rooftops",
    "r02_c3_14_rooftops",
    "r03_c4_15_rooftops",
    "sky01_east_looking_west",
    "sky02_north_looking_south",
    "p4d01_market_produce",
    "p4d04_market_sweets",
    "p4d05_kitchen_dhaba",
    "p4d06_kitchen_courtyard",
])

env = os.environ.copy()
env["TMPDIR"] = "/dev/shm/w21_cap_tmp"

runner_code = f"""
import os, subprocess, time
env = os.environ.copy()
env["TMPDIR"] = "/dev/shm/w21_cap_tmp"
cmd = [
    "python3", "research/qa/part5-w21/capture_w21.py",
    "--port", "3121", "--phase", "r2", "--skip-existing",
    "--width", "480", "--height", "270", "--rd", "140", "--tier", "potato",
    "--out-dir", "/dev/shm/w21_r2",
    "--ids", {IDS!r},
]
for attempt in range(1, 31):
    print(f"=== ATTEMPT {{attempt}} ===", flush=True)
    rc = subprocess.call(cmd, cwd="/tmp/p5w21", env=env)
    print(f"=== ATTEMPT {{attempt}} EXIT {{rc}} ===", flush=True)
    if rc == 0:
        break
    time.sleep(4)
"""

log_f = open("/dev/shm/w21_r2.log", "w")
p = subprocess.Popen(
    ["python3", "-c", runner_code],
    cwd="/tmp/p5w21",
    env=env,
    stdin=subprocess.DEVNULL,
    stdout=log_f,
    stderr=subprocess.STDOUT,
    start_new_session=True,
)
print(f"Launched r2 capture loop PID={p.pid} (41 cameras = 123 frames) -> /dev/shm/w21_r2.log")
