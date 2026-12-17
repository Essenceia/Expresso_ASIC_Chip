set project_dir [lindex $argv 0]
set project_name [lindex $argv 1]
set src_path [lindex $argv 2]
if { $argc > 3 } {
	set use_gates [lindex $argv 3]
	set gate_nl [lindex $argv 4] 
	set gate_lib [lindex $argv 5] 
} else {
	set use_gates false
}

puts "Creating project $project_name at path [pwd]/$project_dir"
create_project -part xc7a35ticpg236-1L -force $project_name $project_dir

# load src
read_verilog -sv [glob *.v]

if { $use_gates } {
	set_property verilog_define USE_GATE_NL=1 [current_fileset]
	read_verilog -sv $gate_nl
	read_verilog -sv $gate_lib
} else {
	puts "Reading system verilog sources src:'$src_path'"
	read_verilog -sv $src_path/chip_top.sv
	read_verilog -sv $src_path/chip_core.sv
	read_verilog -sv $src_path/sync_rst.v
	read_verilog -sv $src_path/eth_metrics.v
	read_verilog -sv $src_path/coffeepot/src/coffeepot.v
	read_verilog -sv $src_path/coffeepot/src/aiguilleur.v
	read_verilog -sv $src_path/coffeepot/src/mac_addr_table.v
	read_verilog -sv $src_path/coffeepot/src/switch_mac_rx.v
	read_verilog -sv $src_path/coffeepot/src/switch_mac_tx.v
	read_verilog -sv $src_path/coffeepot/src/rmii.v
	read_verilog -sv $src_path/coffeepot/src/switch.v
	read_verilog -sv $src_path/coffeepot/src/utils.v
	read_verilog -sv $src_path/coffeepot/src/arbitor.v
	read_verilog -sv $src_path/coffeepot/src/lookup.v
	read_verilog -sv $src_path/coffeepot/src/ttnn_timer.v
	read_verilog -sv $src_path/coffeepot/src/replacement_policy.v
	read_verilog -sv $src_path/coldbrew/src/coldbrew.v
	read_verilog -sv $src_path/coldbrew/src/crc_8.v
	read_verilog -sv $src_path/coldbrew/src/death_of_the_universe_counter.v
	read_verilog -sv $src_path/coldbrew/src/broadcast_timer.v
	read_verilog -sv $src_path/coldbrew/src/mac_conf.v
	read_verilog -sv $src_path/coldbrew/src/mac_rx.v
	read_verilog -sv $src_path/coldbrew/src/mac_tx.v
	read_verilog -sv $src_path/jtag/src/jtag.v
	read_verilog -sv $src_path/jtag/src/ir.v
	read_verilog -sv $src_path/jtag/src/bsc.v
	read_verilog -sv $src_path/jtag/src/bsc_inner.v
}
read_xdc [glob *.xdc]
read_xdc "../src/coldbrew/src/lan8720a.sdc"

# to save the hastle of calling synth with top specified
set_property top emulator [current_fileset]

close_project
exit 0
