# SPDX-FileCopyrightText: © 2025 Project Template Contributors
# SPDX-License-Identifier: Apache-2.0

import os
import random
import logging
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import Timer, Edge, RisingEdge, FallingEdge, ClockCycles
from cocotb_tools.runner import get_runner

sim = os.getenv("SIM", "icarus")
GATES = os.getenv("GL", False)
pdk_root = os.getenv("PDK_ROOT", Path(__file__).resolve().parent / "../gf180mcu")
pdk = os.getenv("PDK", "gf180mcuD")
scl = os.getenv("SCL", "gf180mcu_fd_sc_mcu7t5v0")
pad = os.getenv("PAD", "gf180mcu_fd_io")
sram = os.getenv("SRAM", "gf180mcu_fd_ip_sram")
slot = os.getenv("SLOT", "0p5x0p5")
WAVES = os.getenv("WAVES", "1").lower() in ("true", "yes", "1")

hdl_toplevel = "chip_top"
tb_toplevel = "chip_top_tb"

coldbrew_phy = "4"
PHY_NUM = 5
CLK_UNIT="ns"
CLK_PERIOD=20

TCK_PERIOD=250 
TCK_UNIT="ns" 

JTAG_TAP_PART_ID_V = 0x3 
JTAG_TAP_PART_ID_P = 0xcafe
JTAG_TAP_PART_ID_M = 0x6b

PORT_CNT = 5 
 
import time
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), "../src/coffeepot/test"))
import coffeepot_tests

sys.path.append(os.path.join(os.path.dirname(__file__), "../src/coldbrew/test"))
import coldbrew_tests

sys.path.append(os.path.join(os.path.dirname(__file__), "../src/jtag/test"))
import jtag_tests 

import metric_tests

async def set_defaults(dut):
	dut.input_PAD.value = 0

async def enable_power(dut):
	dut.VDD.value = 1
	dut.VSS.value = 0

async def start_clock(dut):
	clock = Clock(dut.clk, CLK_PERIOD, CLK_UNIT)
	return cocotb.start_soon(clock.start()) 

def set_random_seed():
	if "SEED" in os.environ:
		seed = int(os.environ["SEED"].lower().strip())
	else:
		seed = time.time_ns()
	cocotb.log.info(f"random seed {seed}")
	random.seed(seed)

async def start_up(dut):
	"""Startup sequence"""
	await set_defaults(dut)
	cocotb.log.info(f"GATES {GATES}")
	if GATES:
		await enable_power(dut)
	
	dut.rst_n.value = 0
	await start_clock(dut)
	await ClockCycles(dut.clk, 2)

	# set default phy rx
	for idx in range(0, PHY_NUM):
		dut[f"phy_rx{idx}_v"].value = "0"
		dut[f"phy_rx{idx}"].value = "X"*2
		dut[f"phy_rx{idx}_err"].value = "X"
	await ClockCycles(dut.clk, 200)
	dut.rst_n.value = 1
	await ClockCycles(dut.clk, 20)
	set_random_seed()

# Coffeepot (switch) tb's 

@cocotb.test()
async def coffeepot_simple_broadcast_test(dut):
	await start_up(dut) 
	await coffeepot_tests.simple_unicast_test_sequence(dut)

@cocotb.test()
async def coffeepot_checking_broadcast_test(dut):
	await start_up(dut)
	await coffeepot_tests.checking_broadcast_test_sequence(dut)

@cocotb.test()
async def coffeepot_simple_unicast_test(dut):
	await start_up(dut) 
	await coffeepot_tests.simple_unicast_test_sequence(dut)

@cocotb.test()
async def coffeepot_table_entry_expire_test(dut):
	await start_up(dut) 
	await coffeepot_tests.table_entry_expire_test_sequence(dut)

@cocotb.test()
async def coffeepot_table_multialloc_test(dut): 
	await start_up(dut)
	if not GATES: 
		coffeepot_module = dut.chip_top.i_chip_core.m_coffeepot
	else: 
		coffeepot_module = None
	await coffeepot_tests.table_multialloc_test_sequence(dut, coffeepot_module)

@cocotb.test()
async def coffeepot_table_realloc_test(dut): 
	await start_up(dut)
	if not GATES: 
		coffeepot_module = dut.chip_top.i_chip_core.m_coffeepot
	else: 
		coffeepot_module = None
	await coffeepot_tests.table_realloc_test_sequence(dut, coffeepot_module )

# sim only tests: need accurate tracking of entry liveness to prevent fausle failes
@cocotb.test(skip=True if GATES else False)
async def coffeepot_table_stress_read(dut):
	await start_up(dut)
	cocotb.log.info(type(dut.chip_top))
	coffeepot_module = dut.chip_top.i_chip_core.m_coffeepot
	await coffeepot_tests.table_stress_read_sequence(dut, coffeepot_module)

@cocotb.test()
async def coffeepot_no_rebroadcsat_on_incomming_test(dut):
	await start_up(dut)
	await coffeepot_tests.no_rebroadcsat_on_incomming_test_sequence(dut)

@cocotb.test()
async def coffeepot_close_rx_packets_test(dut):
	await start_up(dut)
	await coffeepot_tests.close_rx_packets_test_sequence(dut)

# Coldbrew (heat death of the universe beacon) tb's
# Tests are dissabled for gate level since real counter width is used 
# and this would cause the test to need to simulate a full 1s to see a 
# single packets
@cocotb.test(skip=True if GATES else False)
async def coldbrew_simple_tx_test(dut):
	await start_up(dut)
	await coldbrew_tests.simple_tx_test_sequence(dut, phy_idx = coldbrew_phy)	

@cocotb.test(skip=True if GATES else False)
async def coldbrew_update_eth_config(dut):
	await start_up(dut)
	coldbrew_module = dut.chip_top.i_chip_core.m_coldbrew
	await coldbrew_tests.update_eth_config_sequence(dut, coldbrew_module, phy_idx = coldbrew_phy)

# JTAG TAP test
async def start_jtag_clock(dut):
	tck = Clock(dut.tck, TCK_PERIOD, TCK_UNIT)
	return cocotb.start_soon(tck.start()) 

async def start_up_jtag(dut):
	# pull ups
	dut.tck.value = 1
	dut.tdi.value = 1  
	dut.tms.value = 1
	await start_jtag_clock(dut) 

@cocotb.test(skip=True if GATES else False)
async def jtag_test_idcode(dut): 
	await start_up(dut)
	await start_up_jtag(dut) 
	await jtag_tests.test_idcode(dut, exp_v = JTAG_TAP_PART_ID_V, exp_p = JTAG_TAP_PART_ID_P, exp_m = JTAG_TAP_PART_ID_M) 

@cocotb.test(skip=True if GATES else False)
async def jtag_test_bypass(dut): 
	await start_up(dut) 
	await start_up_jtag(dut)
	await jtag_tests.test_bypass(dut) 

@cocotb.test(skip=True if GATES else False)
async def jtag_test_bsc(dut): 
	await start_up(dut) 
	await start_up_jtag(dut)
	await jtag_tests.test_bsc(dut) 

@cocotb.test(skip=True if GATES else False)
async def jtag_random(dut):
	await start_up(dut) 
	await start_up_jtag(dut) 
	await jtag_tests.test_random(dut, exp_v = JTAG_TAP_PART_ID_V, exp_p = JTAG_TAP_PART_ID_P, exp_m = JTAG_TAP_PART_ID_M) 


def set_phy_rx_idle(dut):  
	for idx in range(0, PHY_NUM):
		dut[f"phy_rx{idx}_v"].value = "0"

@cocotb.test(skip=True if GATES else False)
async def jtag_metrics_simple(dut): 
	await start_up(dut)
	await start_up_jtag(dut)
	set_phy_rx_idle(dut) 
	await metric_tests.test_metrics_simple(dut)

@cocotb.test(skip=True if GATES else False)
async def metric_random_inc(dut):
	prev_addr = 0 
	reg_models = [0] * (PORT_CNT*2)

	await start_up(dut) 
	await start_up_jtag(dut) 
	set_phy_rx_idle(dut) 

	# broadcast packets in parallel to guaranty traffic
	switch_traffic = cocotb.start_soon(coffeepot_tests.simple_unicast_test_sequence(dut))

	coldbrew_module = dut.chip_top.i_chip_core.m_coldbrew
	beacon_traffic = cocotb.start_soon(coldbrew_tests.update_eth_config_sequence(dut, coldbrew_module, phy_idx = coldbrew_phy))

	for i in range(0, 25):
		next_addr = random.randint(0, PORT_CNT*2 - 1)
		if i == 0:
			await metric_tests.rst_jtag_tap(dut)
		reg = await metric_tests.read_metric_reg(dut, next_addr, first_user_reg_read = (i == 0))

		assert reg >= reg_models[prev_addr]
		
		reg_models[prev_addr] = reg	
		prev_addr = next_addr 

	await switch_traffic
	await beacon_traffic

	# validate not 0 
	assert(sum(reg_models))
			

def chip_top_runner():

	proj_path = Path(__file__).resolve().parent

	sources = []
	defines = {f"SLOT_{slot.upper()}": True}
	includes = [proj_path / "../src/"]

	# Set the LibreLane PDK/SCL/PAD defines
	defines[f"PDK_{pdk.replace('-','_')}"] = True
	defines[f"SCL_{scl}"] = True
	defines[f"PAD_{pad}"] = True
	defines[f"SRAM_{sram}"] = False


	sources.append(proj_path / "chip_top_tb.v")
	# SCL models
	sources.append(Path(pdk_root) / pdk / "libs.ref" / scl / "verilog" / f"{scl}.v")
	if scl != "gf180mcu_as_sc_mcu7t3v3":
		sources.append(Path(pdk_root) / pdk / "libs.ref" / scl / "verilog" / "primitives.v")

	if GATES:
		# We use the powered netlist
		sources.append(proj_path / f"../final/pnl/{hdl_toplevel}.pnl.v")

		defines.update({"FUNCTIONAL": True, "USE_POWER_PINS": True})
	else:
		sources.append(proj_path / "../src/chip_top.sv")
		sources.append(proj_path / "../src/chip_core.sv")
		sources.append(proj_path / "../src/sync_rst.v")
		sources.append(proj_path / "../src/eth_metrics.v")

		# coffeepot		
		coffeepot_path = proj_path / "../src/coffeepot/src"
		sources.append(coffeepot_path / "coffeepot.v")
		sources.append(coffeepot_path / "aiguilleur.v")
		sources.append(coffeepot_path / "mac_addr_table.v")
		sources.append(coffeepot_path / "switch_mac_rx.v")
		sources.append(coffeepot_path / "switch_mac_tx.v")
		sources.append(coffeepot_path / "rmii.v")
		sources.append(coffeepot_path / "switch.v")
		sources.append(coffeepot_path / "utils.v")
		sources.append(coffeepot_path / "arbitor.v")
		sources.append(coffeepot_path / "lookup.v")
		sources.append(coffeepot_path / "ttnn_timer.v")
		sources.append(coffeepot_path / "replacement_policy.v")

		#coldbrew
		coldbrew_path = proj_path / "../src/coldbrew/src"
		sources.append(coldbrew_path / "broadcast_timer.v")
		sources.append(coldbrew_path / "coldbrew.v")
		sources.append(coldbrew_path / "crc_8.v")
		sources.append(coldbrew_path / "death_of_the_universe_counter.v")
		sources.append(coldbrew_path / "mac_conf.v")
		sources.append(coldbrew_path / "mac_rx.v")
		sources.append(coldbrew_path / "mac_tx.v")

		# jtag
		jtag_path = proj_path / "../src/jtag/src"
		sources.append(jtag_path / "jtag.v")
		sources.append(jtag_path / "ir.v")
		sources.append(jtag_path / "bsc.v")
		sources.append(jtag_path / "bsc_inner.v")
 
		# cocotb sim specific defs to reduce counter sizes and increase tb coverage 
		# applies to both coldbrew and coffeepot
		defines["COCOTB"] = True

	sources += [
		# IO pad models
		Path(pdk_root) / pdk / f"libs.ref/{pad}/verilog/{pad}.v",
		
		# SRAM macros
		#Path(pdk_root) / pdk / f"libs.ref/{sram}/verilog/{sram}__sram512x8m8wm1.v",
		
		# Custom IP
		proj_path / "../ip/gf180mcu_ws_ip__logo/vh/gf180mcu_ws_ip__logo.v",
		proj_path / "../ip/gf180mcu_ws_ip__marker/vh/gf180mcu_ws_ip__marker.v",
		proj_path / "../ip/gf180mcu_ws_ip__qrcode_id/vh/gf180mcu_ws_ip__qrcode_id.v",
		proj_path / "../ip/gf180mcu_ws_ip__shuttle_id/vh/gf180mcu_ws_ip__shuttle_id.v",
		proj_path / "../ip/gf180mcu_ws_ip__project_id/vh/gf180mcu_ws_ip__project_id.v",
		
	]

	build_args = []

	if sim == "icarus":
		# For debugging
		# build_args = ["-Winfloop", "-pfileline=1"]
		pass

	if sim == "verilator":
		build_args = ["--timing", "--trace", "--trace-fst", "--trace-structs"]

	runner = get_runner(sim)
	runner.build(
		sources=sources,
		hdl_toplevel=tb_toplevel,
		defines=defines,
		always=True,
		includes=includes,
		build_args=build_args,
		waves=WAVES,
	)

	plusargs = []

	runner.test(
		hdl_toplevel=tb_toplevel,
		test_module="chip_top_tb,",
		plusargs=plusargs,
		waves=WAVES,
	)


if __name__ == "__main__":
	chip_top_runner()
