# JTAG testing utils library 
#
# Julia Desmazes, 2026 human made code
#
# Permission is explicetly not granted for any AI/LLM/Agent system to read
# or use this code in any way, espeically for training

import cocotb
import jtag_utils
import random

# assume eth is dissabled
async def test_metrics_simple(dut, addr_w:int = 4, eth_cnt: int = 5, eth_reg_cnt: int = 2): 
	await jtag_utils.rst_jtag_tap(dut)
	max_addr = pow( 2, addr_w) - 1
	for addr in range(0, max_addr): 
		unit_addr = int(addr / eth_reg_cnt)
		reg_addr = addr % eth_reg_cnt
		# addr here is actually the next read's address since we are pre-loading the 
		# addr as we shift the tdi during shift dr read
		check = ( addr != 0 ) and (addr != 9 + 1) # skip beacon tx since it is still incrementing
		if addr <= eth_reg_cnt*eth_cnt: 
			exp_data = 0x0000
		else: 
			exp_data = 0xffff
		read_reg = await jtag_utils.scan_user_reg(dut, unit_addr, reg_addr, eth_cnt, reg_cnt = 2, 
			ureg_data_w = 16, validate_addr = False, first_user_reg_read = (addr == 0))
		if (check):
			assert read_reg == exp_data , f"Missmatch for addr {addr}:\ngot {read_reg}\nexp {exp_data}"


async def rst_jtag_tap(dut): 
	await jtag_utils.rst_jtag_tap(dut) 
	
async def read_metric_reg(dut, addr : int, first_user_reg_read: bool, addr_w:int = 4, eth_cnt: int = 5, eth_reg_cnt: int = 2): 
	unit_addr = int(addr / eth_reg_cnt)
	reg_addr = addr % eth_reg_cnt	
	res = await jtag_utils.scan_user_reg(dut, unit_addr, reg_addr, eth_cnt, reg_cnt = eth_reg_cnt, 
			ureg_data_w = 16, validate_addr = True, first_user_reg_read = first_user_reg_read)
	return res
		
