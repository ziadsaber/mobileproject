import numpy as np
import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt

c = 3e8  

def calculate():
    try:
        # ---------------- INPUTS ----------------
        freq = float(entry_freq.get())        
        pt_dbm = float(entry_pt.get())        
        gt_db = float(entry_gt.get())         
        gr_db = float(entry_gr.get())         
        d_min = float(entry_dmin.get())       
        d_max = float(entry_dmax.get())       
        ht = float(entry_ht.get())            
        hr = float(entry_hr.get())            
        sens = float(entry_sens.get())        

        d = np.linspace(d_min, d_max, 500)

        # ---------------- CONVERSIONS ----------------
        f_hz = freq * 1e6
        wavelength = c / f_hz

        pt_w = 10 ** ((pt_dbm - 30) / 10)
        gt = 10 ** (gt_db / 10)
        gr = 10 ** (gr_db / 10)

        # ---------------- FRIIS RECEIVED POWER ----------------
        pr_friis_w = pt_w * gt * gr * (wavelength / (4 * np.pi * d)) ** 2
        pr_friis_dbm = 10 * np.log10(pr_friis_w) + 30

        # ---------------- FRIIS PATH LOSS ----------------
        pl_friis_db = pt_dbm + gt_db + gr_db - pr_friis_dbm

        # ---------------- 2-RAY RECEIVED POWER ----------------
        pr_2ray_w = pt_w * gt * gr * (ht * hr / d**2) ** 2
        pr_2ray_dbm = 10 * np.log10(pr_2ray_w) + 30

        # ---------------- 2-RAY PATH LOSS ----------------
        pl_2ray_db = pt_dbm + gt_db + gr_db - pr_2ray_dbm

        # ---------------- COVERAGE BOUNDARY ----------------
        friis_cov = None
        tworay_cov = None
        friis_pl_cov = None
        tworay_pl_cov = None

        for i in range(len(d)):
            if pr_friis_dbm[i] <= sens and friis_cov is None:
                friis_cov = d[i]
                friis_pl_cov = pl_friis_db[i]

            if pr_2ray_dbm[i] <= sens and tworay_cov is None:
                tworay_cov = d[i]
                tworay_pl_cov = pl_2ray_db[i]

        # ---------------- RESULTS ----------------
        msg = ""

        if friis_cov:
            msg += f"Friis coverage distance: {friis_cov:.2f} m\n"
            msg += f"Friis path loss at coverage: {friis_pl_cov:.2f} dB\n"
        else:
            msg += "Friis: Sensitivity not reached\n"

        if tworay_cov:
            msg += f"2-Ray coverage distance: {tworay_cov:.2f} m\n"
            msg += f"2-Ray path loss at coverage: {tworay_pl_cov:.2f} dB\n"
        else:
            msg += "2-Ray: Sensitivity not reached\n"

        messagebox.showinfo("Coverage Result", msg)

        # ---------------- PLOT ----------------
        plt.figure()
        plt.plot(d, pr_friis_dbm, label="Friis Model")
        plt.plot(d, pr_2ray_dbm, label="2-Ray Model")
        plt.axhline(y=sens, linestyle="--", label="Receiver Sensitivity")

        if friis_cov:
            plt.axvline(friis_cov, linestyle=":", label=f"Friis Max = {friis_cov:.1f} m")
        if tworay_cov:
            plt.axvline(tworay_cov, linestyle=":", label=f"2-Ray Max = {tworay_cov:.1f} m")

        plt.xlabel("Distance (m)")
        plt.ylabel("Received Power (dBm)")
        plt.title("Received Power vs Distance")
        plt.grid(True)
        plt.legend()
        plt.show()

    except Exception as e:
        messagebox.showerror("Error", str(e))


# ---------------- GUI ----------------
root = tk.Tk()
root.title("Friis & 2-Ray Path Loss Tool")

labels = [
    "Frequency (MHz)",
    "Transmit Power (dBm)",
    "Tx Antenna Gain (dB)",
    "Rx Antenna Gain (dB)",
    "Min Distance (m)",
    "Max Distance (m)",
    "Tx Height (m)",
    "Rx Height (m)",
    "Receiver Sensitivity (dBm)"
]

entries = []

for i, text in enumerate(labels):
    tk.Label(root, text=text).grid(row=i, column=0, padx=5, pady=5, sticky="w")
    e = tk.Entry(root)
    e.grid(row=i, column=1, padx=5, pady=5)
    entries.append(e)

(entry_freq, entry_pt, entry_gt, entry_gr,
 entry_dmin, entry_dmax, entry_ht, entry_hr,
 entry_sens) = entries

tk.Button(root, text="Calculate & Plot", command=calculate).grid(
    row=len(labels), column=0, columnspan=2, pady=10
)

root.mainloop()
