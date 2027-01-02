# Robotic warehouse

A Python order-processing demo for a Quanser QArm and a servo-driven gripper. A barcode identifies products, each product selects a sequence of joint commands, and the checkout routine calculates tax and records the order.

## Hardware trials

[Explore the QArm gripper](https://purav-parikh-1p13.vercel.app/) · [Watch the 70-second lab test](https://purav-parikh-1p13.vercel.app/#testing)

<img src="https://purav-parikh.github.io/puravparikhh.github.io/grip.jpg" width="45%" alt="Gripper closing on a die"> <img src="https://purav-parikh.github.io/puravparikhh.github.io/sponge.jpg" width="45%" alt="QArm gripping a sponge">

These photos and the video show earlier lab trials. The Python demo below simulates the order workflow.

## Try a simulated order

Run `python warehouse.py` with Python 3.11+ from a writable checkout. The default demo uses the standard library to mock the arm and skip physical delays. No hardware or account is required.

| Item | Sample price |
| --- | ---: |
| Sponge | $2.50 |
| Witch hat | $5.00 |
| HST (13%) | $0.98 |
| **Invoice total** | **$8.48** |

The demo issues 22 simulated commands. Each run appends a transaction to orders.csv, so the customer summary accumulates across runs. The mock checks software flow only. It cannot verify grip strength, reach or clearance.

## Hardware context

The original project paired an Autodesk Inventor gripper design with a QArm. The separate hardware path requires the course-provided Common.qarm_interface_wrapper module, scanner and calibrated lab setup. It moves the arm immediately on initialization. Do not run it on an unverified setup.

This portfolio edition uses synthetic prices and a demo identity. Course libraries, accounts and transaction histories are excluded.
