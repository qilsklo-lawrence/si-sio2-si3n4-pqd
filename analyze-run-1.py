import lumapi
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

FSP_FILE = "run1_flat_100nm_Si3N4_200nm_SiO2_on_Si.fsp"

def main():
    fsp = Path(FSP_FILE).resolve()
    if not fsp.exists():
        raise FileNotFoundError(fsp)

    fdtd = None
    try:
        fdtd = lumapi.FDTD(hide=True)
        fdtd.load(str(fsp))

        Rdat = fdtd.getresult("R", "T")
        Tdat = fdtd.getresult("T", "T")

        wl = np.squeeze(Tdat["lambda"]) * 1e9
        R = np.abs(np.squeeze(Rdat["T"]))
        T = np.abs(np.squeeze(Tdat["T"]))
        A = 1 - R - T

        np.savetxt(
            "run1_RTA.csv",
            np.column_stack([wl, R, T, A]),
            delimiter=",",
            header="wavelength_nm,R,T,A",
            comments=""
        )

        plt.figure()
        plt.plot(wl, R, label="R")
        plt.plot(wl, T, label="T")
        plt.plot(wl, A, label="A = 1-R-T")
        plt.xlabel("Wavelength (nm)")
        plt.ylabel("Fraction")
        plt.legend()
        plt.tight_layout()
        plt.savefig("run1_RTA.png", dpi=300)

        print("Saved run1_RTA.csv and run1_RTA.png")

    finally:
        if fdtd is not None:
            fdtd.close()

if __name__ == "__main__":
    main()