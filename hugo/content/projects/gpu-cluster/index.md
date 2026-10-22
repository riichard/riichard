---
title: "62 TFLOP FP64 GPU Cluster"
description: "Eight used V100s at about $140 each: the cheapest double-precision compute on the market by a factor of five."
weight: 3
tag: "HPC · hardware"
---

Most of the GPU market is built for AI, and AI runs in low precision. Physics
solvers don't. When you subtract two nearly equal numbers in a diffusion term, or
accumulate a time integral over millions of steps, 32-bit floats lose the answer.
Plasma turbulence codes, edge-transport solvers and anything you want to
differentiate end to end need **FP64**, double precision.

That turns the usual GPU shopping list upside down. Consumer cards like the RTX
4090 and 5090 run FP64 at 1/64 of their FP32 rate, so they barely do it at all.
Datacenter cards do it properly, but new ones cost as much as a car. So for the
[Tulp Fusion Foundation](https://tulpfusion.com) I went looking for the card
with the most double-precision compute per euro.

## The answer is a 2017 card

The NVIDIA V100 has a 1:2 FP64 ratio: 7.8 TFLOPS of double precision per card.
Hyperscalers are retiring them by the thousand, and the 16 GB SXM2 version sells
for **about $140** on the used market, because it doesn't fit in a normal PC and
16 GB is too little for large AI models. Neither problem matters much for a
solver.

Here is what the alternatives cost on the used market in October 2026:

| Card | FP64 TFLOPS | Memory | Typical price | Price range | TFLOPS per $1,000 |
|---|---:|---|---:|---:|---:|
| **V100 16GB SXM2** | **7.8** | **16 GB HBM2** | **$140** | **$140–230** | **55.7** |
| V100 32GB SXM2 | 7.8 | 32 GB HBM2 | $700 | $650–1,000 | 11.1 |
| A100 40GB SXM4 | 9.7 | 40 GB HBM2e | $2,500 | $2,350–3,000 | 3.9 |
| A100 80GB SXM4 | 9.7 | 80 GB HBM2e | $7,000 | $5,000–9,500 | 1.4 |
| H100 80GB SXM5 | 33.5 | 80 GB HBM3 | $20,000 | $14,000–27,000 | 1.7 |
| L40S | 1.4 | 48 GB GDDR6 | $7,300 | $6,750–8,750 | 0.2 |
| RTX 3090 | 0.6 | 24 GB GDDR6X | $1,300 | $1,100–1,600 | 0.4 |
| RTX 4090 | 1.3 | 24 GB GDDR6X | $2,900 | $2,800–3,000 | 0.4 |
| RTX 5090 | 1.6 | 32 GB GDDR7 | $3,800 | $3,800–5,900 | 0.4 |

Used prices move fast and sources disagree, so the range is the spread of
asking prices across listings and price trackers. In the chart below, the dot
is the typical price and the line is that range.

![FP64 TFLOPS per $1,000 by card](fp64-per-dollar.svg)

Per dollar, the V100 16GB gets **55.7 FP64 TFLOPS per $1,000**. The next best
option is the 32GB version of the same card, at 11.1. The A100 is at 1.4 to
3.9, the H100 at 1.7, and every consumer card is below 1. That is a factor of
five over everything else and a factor of thirty over the current generation.
The ranking doesn't depend on which price you believe: even at the top of its
range, the V100 16GB still gets almost three times as much FP64 per dollar as
the next card at the bottom of its range.
Consumer cards are also getting *more* expensive this autumn, as AI demand
pushes used RTX 5090 prices well above launch price.

## The entry ticket

Put differently: what does it cost to get about 30 TFLOPS of double precision,
the size of a small departmental GPU server?

![Hardware cost for roughly 30 FP64 TFLOPS](cost-30-tflops.svg)

Four V100s on one NVLink carrier board come to **about $1,300**, or $1,700 at
the top of the price range. The same
compute is $10,000 in A100s, $20,000 as a single H100, and more than $70,000 in
gaming cards. And the V100 figure includes its board, while the others are bare
cards, before you've bought a server to put them in.

That changes who gets to do this kind of work. Serious double-precision GPU
compute used to mean an institution, a grant or a cloud bill. At $1,300 it is
a hobby budget.

## What I built

SXM2 cards need a carrier board, and the boards cost more than the cards. My
build:

- 8× V100 16GB SXM2, bought at about €110 each earlier this year
- 2× 4-GPU NVLink carrier boards (TNS-4SXM2-4P54), so each group of four shares
  a 64 GB NVLink pool
- one 10-port PEX88096 PCIe switch card, so all eight GPUs hang off a single
  x16 slot in an ordinary AM4 desktop board
- a 1500 W PSU for the carrier boards, plus the desktop's own 1000 W one
- fans, printed ducts, SlimSAS cables

That came to **about €3,300** for 62.4 TFLOPS of peak FP64.

## Keeping it cool, and quiet

In a DGX-1 these cards are cooled by blowers spinning at 16,000 RPM, at more
than 75 dBA. That is not something you put in an office. The heatsinks are
built for air entering from the side, so I designed a sealed duct for each
row of two GPUs: a 120 mm Noctua fan pushes air in at one end, the duct steers
it through both heatsinks, and a second fan pulls it out at the other end.

<figure class="photo-pair">
  <div class="photos">
    <img src="shroud-bench.jpg" alt="Printed fan ducts assembled on the bench next to a V100 carrier board" loading="lazy" width="1600" height="1200">
    <img src="shroud-fans.jpg" alt="Two Noctua 120 mm fans mounted on the intake end of the printed ducts" loading="lazy" width="1200" height="1600">
  </div>
  <figcaption>Test fit on the bench: pale PETG intakes and heatsink enclosures, black bridges and exhausts.</figcaption>
</figure>

The duct is sealed on purpose. Between the two GPUs the air is above ambient
pressure, so side vents would leak hot air out rather than pull fresh air in.
The two rows sit only 98 mm apart, closer than a 120 mm fan is wide, so the
fans are staggered by 22 mm and the tapers are asymmetric. The fans bolt
through captive M4 nuts instead of self-tapping screws, which split thin
printed flanges.

The first print didn't fit. I had measured the gap between the rows as 41 mm,
and it is 20. Every part had been sized against the wrong number. The lesson:
check the flanges as well as the body, in both directions, before you print.

{{< model src="shroud.glb" download="v100-sxm2-fan-shroud.zip" caption="Final design, one 4-GPU board: intake, heatsink enclosure, gap bridge, enclosure, exhaust" >}}

The files are open hardware under CERN-OHL-P v2: STL for printing, STEP for
CAD, and the parametric [build123d](https://github.com/gumyr/build123d)
source, on GitHub at
[tulpfusion/v100-sxm2-fan-shroud](https://github.com/tulpfusion/v100-sxm2-fan-shroud).
Measure your own board before printing, because carrier boards vary.

## Eight cards, two NVLink groups

The carrier boards are what make this more than eight separate GPUs. Each board
holds four V100s with NVLink between every pair, so a group of four can share
one problem across 64 GB of memory. The two boards
reach each other and the host through a PCIe switch, which is about seven times
slower.

![NVLink topology: two fully connected groups of four GPUs joined by a PCIe switch](nvlink-topology.svg)

In practice a single job runs on one group of four, never across both. Two
large jobs run side by side, or eight small ones, one per card.

Splitting one simulation over four GPUs only pays when each card gets enough
work to hide the communication. Here is what we measured, in double precision,
running one job on a four-GPU group against the same job on a single card:

![Measured speed-up from sharding one job over four NVLink-connected V100s](nvlink-speedup.svg)

The 3D code, a spectral turbulence model we ported to JAX, scales well: 3.3×
on four cards at the largest size that still fits on one. The next size up,
about 33,000 modes, doesn't fit on a single 16 GB card at all. Spread over
four cards it runs at 2.2 seconds per step. The 2D solver gains less, 1.2× to
1.8×, because a 2D FFT has little work to spread around compared with the
data it has to move. For 2D work the better use of the machine is eight
independent runs. That scales perfectly: in our measurements, eight runs on
eight cards each ran at single-card speed.

## Where that puts us

A small foundation with €3,300 of hardware is not competing with a national
supercomputer. Perlmutter has roughly a thousand times our peak FP64. What
matters is what a research group actually *gets* to use, and there the picture
changes.

![Peak FP64 of whole machines, log scale](scale.svg)

A university group with a few shared V100s has 8–31 TFLOPS and shares it with
everyone else in the department. Time on a large cluster comes from proposals,
quarterly allocations and a queue. Our eight cards are owned and run 24/7. That
is about **70,000 V100-hours a year** with no proposal and no queue. A multi-week
parameter sweep starts when the code is ready, not when the next allocation
round opens.

For the kind of work we do, a fast iteration loop is worth more than peak
FLOPS. You try an idea, measure it, throw it away and try the next one.

## The software question

NVIDIA has moved on from Volta. CUDA 13 dropped support for it, so the V100
stays on the CUDA 12 toolkit. The driver and toolkit keep working; what
matters is whether the software you use still ships CUDA 12 builds.

For us that software is JAX, and the JAX team has been unusually open about
it. In September 2025 they opened an
[RFC on the CUDA 12 deprecation timeline](https://github.com/jax-ml/jax/discussions/31964)
and asked users how long they needed it. We made the case for scientific
computing there. FP64 is something most of JAX's machine-learning users never
touch, but for differentiable physics solvers it is the whole point, and the
V100 is the cheapest card that delivers it. We asked for CUDA 12 builds
through the end of 2027.

The maintainers have kept the CUDA 12 builds going alongside CUDA 13. Their
current plan is to mark CUDA 12 as deprecated in an upcoming release and
remove it some time in 2027. That gives these cards at least another year on
current JAX, and after that a pinned JAX version keeps working. It is a finite
runway, but a long one for hardware that costs $140 a card.

## The catch

It isn't free, and it isn't for everyone:

- **16 GB per card.** Anything bigger has to be sharded over an NVLink
  group, and a problem that outgrows 64 GB has nowhere to go, because the
  PCIe link between the boards is too slow to share one job.
- **Noise.** The V100 is a 300 W card, and at full power the fans are not
  something you want in an office. I cap them at 100 W to keep them quiet.
  That costs less than you'd think, because the power mostly goes into the
  HBM memory, not the arithmetic. At 100 W the cards often still hold about
  two-thirds of their maximum clock, and memory-heavy kernels pull them lower.
  The TFLOPS figures above are spec-sheet peaks at full clock.
- **FP32 and AI training.** A modern consumer card beats the V100 on FP32 per
  watt. If you don't need double precision, don't buy these.
- **Hardware hacking.** SXM2 means carrier boards, a separate PSU
  and 3D-printed ducts. It is not a plug-and-play build.

## Why it matters

Fusion research has plenty of open physics questions that a few people with
good ideas could make progress on, and compute is usually the gatekeeper. A
retired datacenter card at $140 moves that gate a long way. When the A100
reaches the same point in its depreciation curve, the same trick will work
again, with more memory and bandwidth per card.

## Setup notes: BIOS, PCIe switch and drivers

These took the longest to figure out, so here they are for anyone searching
for the same errors. The setup is an AMD AM4 desktop board, an ADT-Link
PEX88096 10-port switch card in the x16 slot, two 4-GPU SXM2 carrier boards
on SlimSAS (SFF-8654) cables, and Arch Linux.

### BIOS

- *Above 4G Decoding*: enabled. *Re-Size BAR*: enabled. *SR-IOV*: enabled.
- Leave the x16 slot on *Auto*. Do **not** bifurcate it in the BIOS: the
  switch card does its own bifurcation (its DIP switch is set to x8x8).
- If the GPUs stop enumerating, check that *CSM* is disabled.
- The V100 has no display output, so keep a small GPU in another slot for
  the board to POST.

### Power

- Feed the carrier board's 24-pin and *all* of its GPU power from the same
  PSU. With mixed PSUs only one GPU reported "power OK".
- Set the carrier board to always-on (AT) mode, not motherboard-triggered.
- Loose SXM2 modules won't power up. Tighten the socket screws evenly, and use
  the board's "GPU self-status OK" LEDs to diagnose.

### Kernel

```
pci=realloc,nocrs initcall_blacklist=simpledrm_platform_driver_init
```

`pci=realloc,nocrs` is required: with the switch present the BIOS drops the
above-4G window and the GPUs' BARs don't get assigned. The `simpledrm`
blacklist stops the kernel from putting a framebuffer on a V100. In
`/etc/modprobe.d/`:

```
options nvidia-drm fbdev=0
options nvidia NVreg_DynamicPowerManagement=0x02
```

### Drivers and CUDA

- NVIDIA driver 580 series (we run 580.173.02, proprietary `dkms`, not the
  open kernel modules). Newer branches and CUDA 13 dropped Volta.
- CUDA 12.x toolkit, and `jax[cuda12]`. Recent PyTorch builds also no longer
  ship Volta kernels, so check before you `pip install`.

### Cross-board GPU copies silently return garbage: clear PCIe ACS

This is the one to know about. Copies between two GPUs on the *same* NVLink
board worked. Copies between GPUs on *different* boards, which go through the
PCIe switch, returned success and delivered garbage: in a 64 MiB test every
sampled byte was wrong. `cudaDeviceCanAccessPeer` said yes, and `nvidia-smi
topo -p2p` said OK. Any multi-GPU JAX/NCCL job spanning both boards simply
hung in its first collective, with the cards showing 100% utilisation.

The cause is PCIe Access Control Services on the switch bridges. With ACS
P2P *Request/Completion Redirect* set, the switch sends peer-to-peer traffic
up to the CPU's root complex instead of routing it directly, and there the
IOMMU drops it (look for `AMD-Vi: IO_PAGE_FAULT` lines in `dmesg` against the
NVIDIA devices). Clearing ACS on the PEX880xx bridges fixes it with no reboot:

```bash
#!/bin/bash
# /usr/local/sbin/clear-pex-acs.sh
for b in $(lspci -D | grep -i "PEX880xx" | cut -d" " -f1); do
    if setpci -s "$b" ECAP_ACS+6.w >/dev/null 2>&1; then
        setpci -s "$b" ECAP_ACS+6.w=0000
    fi
done
```

`setpci` changes don't survive a reboot, so run it from a oneshot systemd
unit (`Type=oneshot`, `RemainAfterExit=yes`, `WantedBy=multi-user.target`).
Afterwards, cross-board copies ran at 6.6 GB/s with every byte correct, and
NVLink copies were unchanged at 47 GB/s. Only clear ACS on a machine you
control: it weakens isolation between devices behind the switch.

The test that matters is copying a known buffer and **checking the bytes**.
A copy that returns without error proves nothing here.

### Which GPUs share NVLink

`nvidia-smi topo -m` shows two groups of four, `{0,4,6,7}` and `{1,2,3,5}`,
which is *not* PCI order. If you run SLURM: `--gres=gpu:4` did not keep a job
on one NVLink group, even with a correct `Links=` matrix in `gres.conf`. To pin
a job to one group, allocate all eight GPUs and set `CUDA_VISIBLE_DEVICES`
yourself.

*Card prices are typical used asking prices in US dollars, October 2026, from
eBay and used-GPU price trackers. They move fast, so treat them as a snapshot.
The build cost is what I paid earlier in 2026, in euros. FP64 numbers are
peak vector FP64 from NVIDIA's spec sheets, with tensor-core FP64 excluded so
every card is compared on the same footing. The script that draws the charts
is in this site's repository under `scripts/gpu_cluster_charts.py`.*
