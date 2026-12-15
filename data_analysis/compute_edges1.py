import ROOT
import math
import sys
import os
import numpy as np
from array import array
import plotting_utils as pu
from paths import plot_dir
import run_config
from selection import load_run, preliminary_cut_on_deltatheta
from results import save_results
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import Rectangle

# colours of the edge plots: plasma (style and palettes in plotting_utils.py)
cmap_white_bg = pu.white_bg_cmap("plasma")
plasma_fucsia = pu.PLASMA["fucsia"]
plasma_blue = pu.PLASMA["blue"]

file = int(sys.argv[1]) if len(sys.argv) > 1 else 8430

PLOT_DIR = plot_dir(file, "edges1")

# DATA: single-track events, angles in urad
df, df_phys = load_run(file)
print("="*50)

# run parameters: deflection peak found in the data, theta_L computed from it
parameters = run_config.get_run_parameters(file, df_phys)
width, height = parameters["width"], parameters["height"]
delta_x = parameters["delta_x"]

# HISTOGRAMS PRE SPATIAL CUT
h_d0_xy = df_phys.Histo2D(("h_d0_xy", "Incoming x vs y of all particles; x [mm]; y [mm]", 600, -3, 3, 170, -8, 9), "Tracks.d0_x", "Tracks.d0_y")
h_d0_Out_xy = df_phys.Histo2D(("h_d0_Out_xy", "Outgoing x vs y of all particles; x [mm]; y [mm]", 600, -3, 3, 170, -8, 9), "Tracks.d0Out_x", "Tracks.d0Out_y")

# FILTER: spatial cut (d0_x and d0_y within the crystal area)
# as first thing i choose a cut on Deltatheta_x to select only channeled particles
df_cut, preliminary_cut = preliminary_cut_on_deltatheta(df_phys, parameters["deflection_peak"], sigma_mult=3.0)

# i look at the beam profile of d0 of those who channeled, and find the region (width x length)
h_d0_xy_ch = df_cut.Histo2D(("h_d0_xy_ch", "Incoming beam - channeled particles; x [mm]; y [mm]", 600, -3, 3, 170, -8, 9), "Tracks.d0_x", "Tracks.d0_y")
h_d0_Out_xy_ch = df_cut.Histo2D(("h_d0_Out_xy_ch", "Outgoing beam - channeled particles; x [mm]; y [mm]", 600, -3, 3, 170, -8, 9), "Tracks.d0Out_x", "Tracks.d0Out_y")

h_d0_x_ch = df_cut.Histo1D(("h_d0_x_ch", "x of channeled particles; x [mm]; Counts", 600, -3, 3), "Tracks.d0_x")
h_d0_y_ch = df_cut.Histo1D(("h_d0_y_ch", "y of channeled particles; y [mm]; Counts", 170, -8, 9), "Tracks.d0_y")
h_d0_Out_x_ch = df_cut.Histo1D(("h_d0_Out_x_ch", "x of channeled particles; x [mm]; Counts", 600, -3, 3), "Tracks.d0Out_x")
h_d0_Out_y_ch = df_cut.Histo1D(("h_d0_Out_y_ch", "y of channeled particles; y [mm]; Counts", 170, -8, 9), "Tracks.d0Out_y")


f_gaus_in = ROOT.TF1("f_gaus_in", "gaus", -8, 9)
h_d0_y_ch.Fit(f_gaus_in, "RQ0")
y_c_in, y_c_in_err = f_gaus_in.GetParameter(1), f_gaus_in.GetParError(1)
f_gaus_out = ROOT.TF1("f_gaus_out", "gaus", -8, 9)
h_d0_Out_y_ch.Fit(f_gaus_out, "RQ0")
y_c_out, y_c_out_err = f_gaus_out.GetParameter(1), f_gaus_out.GetParError(1)

w_in, w_out = 1.0/y_c_in_err**2, 1.0/y_c_out_err**2
y_c = (y_c_in*w_in + y_c_out*w_out) / (w_in + w_out)
y_c_err = (1.0/(w_in + w_out))**0.5

print(f"mean(in) = {y_c_in:.3f} +/- {y_c_in_err:.3f}")
print(f"mean(out) = {y_c_out:.3f} +/- {y_c_out_err:.3f}")

# sliding window method along y
h_y_in = h_d0_y_ch.GetValue()
max_particles = -1
best_y_min_in = 0
for i in range(1, h_y_in.GetNbinsX() + 1):

    current_y_start = h_y_in.GetBinLowEdge(i)
    current_y_end = current_y_start + width
    
    bin_start = i
    bin_end = h_y_in.FindBin(current_y_end)
    
    particles_in_window = h_y_in.Integral(bin_start, bin_end)
    
    if particles_in_window > max_particles:
        max_particles = particles_in_window
        best_y_min_in = current_y_start

y_min_in = best_y_min_in
y_max_in = best_y_min_in + width
print(f"upstream window: [{y_min_in:.3f}:{y_max_in:.3f}]")

h_y_out = h_d0_Out_y_ch.GetValue()
max_particles = -1
best_y_min_out = 0
for i in range(1, h_y_out.GetNbinsX() + 1):

    current_y_start = h_y_out.GetBinLowEdge(i)
    current_y_end = current_y_start + width
    
    bin_start = i
    bin_end = h_y_out.FindBin(current_y_end)
    
    particles_in_window = h_y_out.Integral(bin_start, bin_end)
    
    if particles_in_window > max_particles:
        max_particles = particles_in_window
        best_y_min_out = current_y_start

y_min_out = best_y_min_out
y_max_out = best_y_min_out + width
print(f"downstream window: [{y_min_out:.3f}:{y_max_out:.3f}]")

y_min, y_max = (y_min_in + y_min_out)/2.0, (y_max_in + y_max_out)/2.0

# sliding window method along x since the distribution is not symmetric neither gaussian
h_xy = h_d0_Out_xy_ch.GetValue() if hasattr(h_d0_Out_xy_ch, 'GetValue') else h_d0_Out_xy_ch
y_bin_min = h_xy.GetYaxis().FindBin(y_min)
y_bin_max = h_xy.GetYaxis().FindBin(y_max)
h_x_restricted = h_xy.ProjectionX("h_x_restricted", y_bin_min, y_bin_max)

max_particles = -1
best_x_min = 0
for i in range(1, h_x_restricted.GetNbinsX() + 1):

    current_x_start = h_x_restricted.GetBinLowEdge(i)
    current_x_end = current_x_start + height
    
    bin_start = i
    bin_end = h_x_restricted.FindBin(current_x_end)
    
    particles_in_window = h_x_restricted.Integral(bin_start, bin_end)
    
    if particles_in_window > max_particles:
        max_particles = particles_in_window
        best_x_min = current_x_start

best_x_max = best_x_min + height
print(f"\tOptimal x window: [{best_x_min:.3f} mm, {best_x_max:.3f} mm]")

x_min, x_max = best_x_min - delta_x, best_x_max - delta_x
print(f"\tFinal cut in x (after shift of {delta_x:.3f} mm): x = [{x_min:.4f} mm, {x_max:.4f} mm], y = [{y_min:.4f} mm, {y_max:.4f} mm]")

# book all the lazy operations BEFORE reading any value
mean_node_in_x  = df_cut.Mean("Tracks.d0Err_x")
mean_node_in_y  = df_cut.Mean("Tracks.d0Err_y")
mean_node_out_x = df_cut.Mean("Tracks.d0OutErr_x")
mean_node_out_y = df_cut.Mean("Tracks.d0OutErr_y")
# the first GetValue() runs the single event loop needed
mean_d0Err_in_x  = mean_node_in_x.GetValue()
mean_d0Err_in_y  = mean_node_in_y.GetValue()
mean_d0Err_out_x = mean_node_out_x.GetValue()
mean_d0Err_out_y = mean_node_out_y.GetValue()

# uncertainty due to binning choice in the sliding window (uniform distribution over the bin width -> variance = bin_width^2/12)
bin_w_y = h_y_in.GetBinWidth(1)
bin_w_x = h_x_restricted.GetBinWidth(1)
disc_err_y = bin_w_y / math.sqrt(12)
disc_err_x = bin_w_x / math.sqrt(12)

# quadrature combination: detector resolution + discretization
y_min_err = math.sqrt(mean_d0Err_in_y**2 + disc_err_y**2)
y_max_err = math.sqrt(mean_d0Err_out_y**2 + disc_err_y**2)
x_min_err = math.sqrt(mean_d0Err_in_x**2 + disc_err_x**2)
x_max_err = math.sqrt(mean_d0Err_out_x**2 + disc_err_x**2)

print(f"x = [{x_min:.4f} ± {x_min_err:.4f}, {x_max:.4f} ± {x_max_err:.4f}] mm")
print(f"y = [{y_min:.4f} ± {y_min_err:.4f}, {y_max:.4f} ± {y_max_err:.4f}] mm")


# copies of the histograms used only for the matplotlib figures
plot_h_d0_xy = h_d0_xy.GetValue().Clone("plot_h_d0_xy")

plot_h_d0_Out_xy = h_d0_Out_xy.GetValue().Clone("plot_h_d0_Out_xy")

plot_h_d0_xy_ch = h_d0_xy_ch.GetValue().Clone("plot_h_d0_xy_ch")

plot_h_d0_Out_xy_ch = h_d0_Out_xy_ch.GetValue().Clone("plot_h_d0_Out_xy_ch")

fig0a, axs0a = plt.subplots(2, 2, figsize=(14, 10))
# 1) Incoming all
pu.plot_histo2d(plot_h_d0_xy, ax=axs0a[0,0], xlabel="x [mm]", ylabel="y [mm]", title="Upstream (All)", cmap=cmap_white_bg)
axs0a[0,0].add_patch(Rectangle((x_min, y_min), x_max-x_min, y_max-y_min, fill=False, edgecolor='red', lw=2))
# 2) Outgoing all
pu.plot_histo2d(plot_h_d0_Out_xy, ax=axs0a[0,1], xlabel="x [mm]", ylabel="y [mm]", title="Downstream (All)", cmap=cmap_white_bg)
axs0a[0,1].add_patch(Rectangle((x_min+delta_x, y_min), x_max-x_min, y_max-y_min, fill=False, edgecolor='red', lw=2))
axs0a[0,1].add_patch(Rectangle((x_min, y_min), x_max-x_min, y_max-y_min, fill=False, edgecolor='red', lw=1, ls='--'))

# 3) Incoming channeled
pu.plot_histo2d(plot_h_d0_xy_ch, ax=axs0a[1,0], xlabel="x [mm]", ylabel="y [mm]", title="Upstream (Channeled)", cmap=cmap_white_bg)
axs0a[1,0].add_patch(Rectangle((x_min, y_min), x_max-x_min, y_max-y_min, fill=False, edgecolor='red', lw=2))
# 4) Outgoing channeled
pu.plot_histo2d(plot_h_d0_Out_xy_ch, ax=axs0a[1,1], xlabel="x [mm]", ylabel="y [mm]", title="Downstream (Channeled)", cmap=cmap_white_bg)
axs0a[1,1].add_patch(Rectangle((x_min+delta_x, y_min), x_max-x_min, y_max-y_min, fill=False, edgecolor='red', lw=2))
axs0a[1,1].add_patch(Rectangle((x_min, y_min), x_max-x_min, y_max-y_min, fill=False, edgecolor='red', lw=1, ls='--'))
fig0a.tight_layout()
fig0a.savefig(f"{PLOT_DIR}/spatial_cut_box.pdf", dpi=300)
fig0a.savefig(f"{PLOT_DIR}/spatial_cut_box.png", dpi=300)
plt.close(fig0a)

fig0b, axs0b = plt.subplots(2, 2, figsize=(14, 10))
# 1) Incoming all
pu.plot_histo2d(plot_h_d0_xy, ax=axs0b[0,0], xlabel="x [mm]", ylabel="y [mm]", title="Upstream (All)", cmap=cmap_white_bg)
# 2) Outgoing all
pu.plot_histo2d(plot_h_d0_Out_xy, ax=axs0b[0,1], xlabel="x [mm]", ylabel="y [mm]", title="Downstream (All)", cmap=cmap_white_bg)
# 3) Incoming channeled
pu.plot_histo2d(plot_h_d0_xy_ch, ax=axs0b[1,0], xlabel="x [mm]", ylabel="y [mm]", title="Upstream (Channeled)", cmap=cmap_white_bg)
# 4) Outgoing channeled
pu.plot_histo2d(plot_h_d0_Out_xy_ch, ax=axs0b[1,1], xlabel="x [mm]", ylabel="y [mm]", title="Downstream (Channeled)", cmap=cmap_white_bg)
fig0b.tight_layout()
fig0b.savefig(f"{PLOT_DIR}/spatial_cut_nobox.pdf", dpi=300)
fig0b.savefig(f"{PLOT_DIR}/spatial_cut_nobox.png", dpi=300)


fig0c, ax0c = plt.subplots(figsize=(8, 7))
pu.plot_histo2d(plot_h_d0_xy, ax=ax0c, xlabel="x [mm]", ylabel="y [mm]", title="Incoming beam of all particles", cmap=cmap_white_bg)
ax0c.add_patch(Rectangle((x_min, y_min), x_max-x_min, y_max-y_min, fill=False, edgecolor='red', lw=2))
fig0c.savefig(f"{PLOT_DIR}/spatial_cut2_box.pdf", dpi=300)
fig0c.savefig(f"{PLOT_DIR}/spatial_cut2_box.png", dpi=300)
plt.close(fig0c)


fig1 = plt.figure(figsize=(10, 10))
gs1 = gridspec.GridSpec(2, 2, width_ratios=(3, 1), height_ratios=(1, 3), wspace=0.1, hspace=0.1)

ax_main1 = fig1.add_subplot(gs1[1, 0])
ax_top1 = fig1.add_subplot(gs1[0, 0], sharex=ax_main1)
ax_right1 = fig1.add_subplot(gs1[1, 1], sharey=ax_main1)

# main 2D map
pu.plot_histo2d(plot_h_d0_Out_xy_ch, ax=ax_main1, xlabel="x [mm]", ylabel="y [mm]", cmap=cmap_white_bg, colorbar=False)
# x projection (top)
pu.plot_histo1d(h_d0_Out_x_ch, ax=ax_top1, style="fill", color=plasma_fucsia, ylabel="Counts", alpha=1.0)
ax_top1.tick_params(labelbottom=False); ax_top1.set_xlabel("")
# y projection (right), drawn horizontally
centers_y1, contents_y1, yerr_y1, edges_y1 = pu.th1_to_arrays(h_d0_Out_y_ch)
ax_right1.stairs(contents_y1, edges_y1, fill=True, color=plasma_fucsia, orientation='horizontal', alpha=1.0)
# fit drawn on the right axis with x and y swapped (horizontal orientation)
fy_x, fy_y = pu.tf1_to_curve(f_gaus_out, y_min, y_max)
ax_right1.plot(fy_y, fy_x, color=plasma_blue, lw=1, ls='--') 
ax_right1.tick_params(labelleft=False); ax_right1.set_xlabel("Counts")
pu._style_axes(ax_top1)
pu._style_axes(ax_right1)

fig1.suptitle("Downstream (Channeled)", fontsize=16, y=0.95)

fig1.savefig(f"{PLOT_DIR}/d0_Out_projxy_NObox.pdf", dpi=300)
fig1.savefig(f"{PLOT_DIR}/d0_Out_projxy_NObox.png", dpi=300)
plt.close(fig1)


fig2 = plt.figure(figsize=(10, 10))
gs2 = gridspec.GridSpec(2, 2, width_ratios=(3, 1), height_ratios=(1, 3), wspace=0.1, hspace=0.1)

ax_main2 = fig2.add_subplot(gs2[1, 0])
ax_top2 = fig2.add_subplot(gs2[0, 0], sharex=ax_main2)
ax_right2 = fig2.add_subplot(gs2[1, 1], sharey=ax_main2)

# main 2D map
pu.plot_histo2d(plot_h_d0_xy_ch, ax=ax_main2, xlabel="x [mm]", ylabel="y [mm]", cmap=cmap_white_bg, colorbar=False)
# x projection (top)
pu.plot_histo1d(h_d0_x_ch, ax=ax_top2, style="fill", color=plasma_fucsia, ylabel="Counts", alpha=1.0)
ax_top2.tick_params(labelbottom=False); ax_top2.set_xlabel("")
# y projection (right), drawn horizontally
centers_y2, contents_y2, yerr_y2, edges_y2 = pu.th1_to_arrays(h_d0_y_ch)
ax_right2.stairs(contents_y2, edges_y2, fill=True, color=plasma_fucsia, orientation='horizontal', alpha=1.0)
# fit drawn on the right axis
fy_x2, fy_y2 = pu.tf1_to_curve(f_gaus_in, y_min, y_max)
ax_right2.plot(fy_y2, fy_x2, color=plasma_blue, lw=1, ls='--')
ax_right2.tick_params(labelleft=False); ax_right2.set_xlabel("Counts")
pu._style_axes(ax_top2)
pu._style_axes(ax_right2)

fig2.suptitle("Upstream (Channeled)", fontsize=16, y=0.95)
fig2.savefig(f"{PLOT_DIR}/d0_projxy_NObox.pdf", dpi=300)
fig2.savefig(f"{PLOT_DIR}/d0_projxy_NObox.png", dpi=300)
plt.close(fig2)

# now that we have the crystal area/position, we can apply the spatial cut to the entire dataframe
spatial_cut = f"Tracks.d0_x > {x_min} && Tracks.d0_x < {x_max} && Tracks.d0_y > {y_min} && Tracks.d0_y < {y_max}"
df_phys = df_phys.Filter(spatial_cut, "Spatial Cut (Crystal Area)")

save_results(file, "edges1", {
    "method": "footprint of channeled particles (sliding window)",
    "x_mm": {"min": x_min, "min_err": x_min_err, "max": x_max, "max_err": x_max_err},
    "y_mm": {"min": y_min, "min_err": y_min_err, "max": y_max, "max_err": y_max_err},
    "delta_x_mm": delta_x,
})

print(f"All matplotlib plots saved under {PLOT_DIR}/")



