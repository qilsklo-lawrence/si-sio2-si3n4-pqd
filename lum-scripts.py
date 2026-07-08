import lumapi

# -----------------------------
# Workstation resource settings
# Threadripper Pro 5995WX: 64 cores / 128 threads
# -----------------------------
CPU_PROCESSES = 64
CPU_THREADS = 1

# -----------------------------
# Geometry
# -----------------------------
lambda_min = 0.4e-6
lambda_max = 0.8e-6

x_span = 2.0e-6
y_span = 2.0e-6

si3n4_thick = 100e-9
sio2_thick = 200e-9
si_sub_thick = 1.0e-6

pillar_width = 300e-9
pillar_pitch = 600e-9

sim_z_above = 0.8e-6
sim_z_below = 1.2e-6

# -----------------------------
# Runtime / mesh
# -----------------------------
MESH_ACCURACY = 2
SIMULATION_TIME = 500e-15
AUTO_SHUTOFF = 1e-5

USE_MESH_OVERRIDE = True
MESH_DX = 20e-9
MESH_DY = 20e-9
MESH_DZ = 10e-9

# -----------------------------
# Materials
# Adjust names if your material DB differs
# -----------------------------
MAT_SI = "Si (Silicon) - Palik"
MAT_SIO2 = "SiO2 (Glass) - Palik"
MAT_SI3N4 = "Si3N4 (Silicon Nitride) - Luke"


def configure_threadripper_resources(fdtd):
    try:
        n = fdtd.addresource("FDTD")
        fdtd.setresource("FDTD", n, "name", "Threadripper 5995WX local CPU")
        fdtd.setresource("FDTD", n, "device type", "CPU")
        fdtd.setresource("FDTD", n, "processes", CPU_PROCESSES)
        fdtd.setresource("FDTD", n, "threads", CPU_THREADS)
        fdtd.setresource("FDTD", n, "capacity", 1)
        fdtd.setresource("FDTD", n, "active", 1)
    except Exception as e:
        print("Resource setup warning:", e)
        print("If needed, set manually: processes=64, threads=1, capacity=1.")


def clear(fdtd):
    fdtd.switchtolayout()
    fdtd.deleteall()


def add_si_substrate(fdtd):
    fdtd.addrect()
    fdtd.set("name", "Si substrate")
    fdtd.set("material", MAT_SI)
    fdtd.set("x span", x_span)
    fdtd.set("y span", y_span)
    fdtd.set("z min", -(sio2_thick + si_sub_thick))
    fdtd.set("z max", -sio2_thick)


def add_blanket_sio2(fdtd):
    fdtd.addrect()
    fdtd.set("name", "blanket SiO2 layer")
    fdtd.set("material", MAT_SIO2)
    fdtd.set("x span", x_span)
    fdtd.set("y span", y_span)
    fdtd.set("z min", -sio2_thick)
    fdtd.set("z max", 0)


def add_blanket_si3n4(fdtd):
    fdtd.addrect()
    fdtd.set("name", "blanket Si3N4 layer")
    fdtd.set("material", MAT_SI3N4)
    fdtd.set("x span", x_span)
    fdtd.set("y span", y_span)
    fdtd.set("z min", 0)
    fdtd.set("z max", si3n4_thick)


def pillar_centers():
    nx = int(x_span / pillar_pitch)
    ny = int(y_span / pillar_pitch)

    centers = []

    for i in range(-nx // 2, nx // 2 + 1):
        for j in range(-ny // 2, ny // 2 + 1):
            x = i * pillar_pitch
            y = j * pillar_pitch

            if abs(x) + pillar_width / 2 > x_span / 2:
                continue
            if abs(y) + pillar_width / 2 > y_span / 2:
                continue

            centers.append((i, j, x, y))

    return centers


def add_si3n4_remaining_pillars(fdtd):
    """
    Remaining protected Si3N4 mesas after 100 nm RIE etch.
    This represents etching completely through the Si3N4 everywhere except
    the square protected pillar regions.
    """
    for i, j, x, y in pillar_centers():
        fdtd.addrect()
        fdtd.set("name", f"remaining_Si3N4_pillar_{i}_{j}")
        fdtd.set("material", MAT_SI3N4)
        fdtd.set("x span", pillar_width)
        fdtd.set("y span", pillar_width)
        fdtd.set("z min", 0)
        fdtd.set("z max", si3n4_thick)
        fdtd.set("x", x)
        fdtd.set("y", y)


def add_sio2_remaining_pillars(fdtd):
    """
    Remaining protected SiO2 mesas after 300 nm RIE etch.
    This represents etching through both Si3N4 and SiO2 everywhere except
    the square protected pillar regions.
    """
    for i, j, x, y in pillar_centers():
        fdtd.addrect()
        fdtd.set("name", f"remaining_SiO2_pillar_{i}_{j}")
        fdtd.set("material", MAT_SIO2)
        fdtd.set("x span", pillar_width)
        fdtd.set("y span", pillar_width)
        fdtd.set("z min", -sio2_thick)
        fdtd.set("z max", 0)
        fdtd.set("x", x)
        fdtd.set("y", y)


def add_fdtd_region(fdtd):
    fdtd.addfdtd()
    fdtd.set("dimension", "3D")
    fdtd.set("x span", x_span)
    fdtd.set("y span", y_span)
    fdtd.set("z min", -(sio2_thick + sim_z_below))
    fdtd.set("z max", si3n4_thick + sim_z_above)

    fdtd.set("x min bc", "Periodic")
    fdtd.set("x max bc", "Periodic")
    fdtd.set("y min bc", "Periodic")
    fdtd.set("y max bc", "Periodic")
    fdtd.set("z min bc", "PML")
    fdtd.set("z max bc", "PML")

    fdtd.set("mesh accuracy", MESH_ACCURACY)
    fdtd.set("simulation time", SIMULATION_TIME)
    fdtd.set("auto shutoff min", AUTO_SHUTOFF)


def add_mesh_override(fdtd):
    if not USE_MESH_OVERRIDE:
        return

    fdtd.addmesh()
    fdtd.set("name", "fine mesh around etched stack")
    fdtd.set("x span", x_span)
    fdtd.set("y span", y_span)
    fdtd.set("z min", -sio2_thick)
    fdtd.set("z max", si3n4_thick)
    fdtd.set("dx", MESH_DX)
    fdtd.set("dy", MESH_DY)
    fdtd.set("dz", MESH_DZ)


def add_source_and_monitors(fdtd):
    fdtd.addplane()
    fdtd.set("name", "normal incidence plane wave")
    fdtd.set("injection axis", "z")
    fdtd.set("direction", "Backward")
    fdtd.set("x span", x_span)
    fdtd.set("y span", y_span)
    fdtd.set("z", si3n4_thick + 0.5e-6)
    fdtd.set("wavelength start", lambda_min)
    fdtd.set("wavelength stop", lambda_max)

    fdtd.addpower()
    fdtd.set("name", "R")
    fdtd.set("monitor type", "2D Z-normal")
    fdtd.set("x span", x_span)
    fdtd.set("y span", y_span)
    fdtd.set("z", si3n4_thick + 0.65e-6)

    fdtd.addpower()
    fdtd.set("name", "T")
    fdtd.set("monitor type", "2D Z-normal")
    fdtd.set("x span", x_span)
    fdtd.set("y span", y_span)
    fdtd.set("z", -(sio2_thick + 0.5e-6))


def finish_and_run(fdtd, filename):
    add_fdtd_region(fdtd)
    add_mesh_override(fdtd)
    add_source_and_monitors(fdtd)

    fdtd.setglobalmonitor("frequency points", 101)

    fdtd.save(filename)
    fdtd.run()
    fdtd.save(filename)


def run1_flat_stack(fdtd):
    """
    Run 1:
    100 nm blanket Si3N4 on 200 nm blanket SiO2 on Si substrate.
    Everything flat.
    """
    clear(fdtd)

    add_si_substrate(fdtd)
    add_blanket_sio2(fdtd)
    add_blanket_si3n4(fdtd)

    finish_and_run(fdtd, "run1_flat_100nm_Si3N4_200nm_SiO2_on_Si.fsp")


def run2_etch_si3n4_only(fdtd):
    """
    Run 2:
    Existing stack etched 100 nm deep through Si3N4 only.

    Result:
    Si3N4 remains only as square protected mesas/pillars.
    SiO2 remains blanket and flat underneath.
    """
    clear(fdtd)

    add_si_substrate(fdtd)
    add_blanket_sio2(fdtd)
    add_si3n4_remaining_pillars(fdtd)

    finish_and_run(fdtd, "run2_100nm_etch_Si3N4_pillars_on_blanket_SiO2_on_Si.fsp")


def run3_etch_si3n4_and_sio2(fdtd):
    """
    Run 3:
    Existing stack etched 300 nm deep through Si3N4 + SiO2 down to Si.

    Result:
    Protected regions remain as composite Si3N4/SiO2 square mesas.
    Between mesas, Si is exposed.
    """
    clear(fdtd)

    add_si_substrate(fdtd)
    add_sio2_remaining_pillars(fdtd)
    add_si3n4_remaining_pillars(fdtd)

    finish_and_run(fdtd, "run3_300nm_etch_Si3N4_SiO2_pillars_down_to_Si.fsp")


if __name__ == "__main__":
    fdtd = lumapi.FDTD()

    configure_threadripper_resources(fdtd)

    run1_flat_stack(fdtd)
    run2_etch_si3n4_only(fdtd)
    run3_etch_si3n4_and_sio2(fdtd)

    fdtd.close()