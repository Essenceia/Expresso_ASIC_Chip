`default_nettype none

module emulator #(
	parameter SWITCH_W = 3,
	parameter PMOD_W = 8,
	parameter LED_W = 16,

	localparam MAC_W = 48,
	parameter [MAC_W-1:0] COLDBREW_MAC = 48'h0090CF00CAFE 
)
(
   	input wire clk_phy_i, /* RMII ref clk 50MHz */
 
	// PmodA	
	input  wire [1:0]  phy_rx_i,
	input  wire        phy_rx_v_i,
	input  wire        phy_rx_err_i,
	output  wire [1:0] phy_tx_o,
	output  wire       phy_tx_v_o,

	// JTAG - PmodC 
	input  wire tck_i,
    input  wire tdi_i, 
    input  wire tms_i,
    output wire tdo_o,
	
	// Misc
	input wire  [SWITCH_W-1:0] switch_i,
	output wire [LED_W-1:0]    led_o,

	output wire [11:0]        unused_o
);
wire [4:0] uo_out_unused; 

wire clk_ibuf, clk_pll, clk_pll_feedback; 
(* keep, dont_touch *) wire clk;
wire pll_lock;
reg  pll_lock_q;
wire rst_n_async;
wire rst_n;
 
wire [7:0] ui_in;
wire [7:0] uio_in; 

wire [7:0] uo_out; 
wire [7:0] uio_out;
wire [7:0] uio_oe;

wire tx_phase_async;

/* clk */
IBUF m_ibuf_clk(
	.I(clk_phy_i),
	.O(clk_ibuf)
);

PLLE2_BASE #(
   .CLKFBOUT_MULT(20),        
   .CLKIN1_PERIOD(20.0),      
   .CLKOUT0_DIVIDE(20),
   .DIVCLK_DIVIDE(1)
) m_global_clk_pll (
   .CLKFBIN(clk_pll_feedback),
   .CLKFBOUT(clk_pll_feedback),
   .CLKIN1(clk_ibuf),    
   .CLKOUT0(clk_pll),
/* verilator lint_off PINCONNECTEMPTY */
   .CLKOUT1(),
   .CLKOUT2(),
   .CLKOUT3(),
   .CLKOUT4(),
   .CLKOUT5(),
/* verilator lint_on PINCONNECTEMPTY */
   .LOCKED(pll_lock),
   .PWRDWN(1'b0),
   .RST(~rst_n_async) 
);

BUFG m_bufg_clk(
	.I(clk_pll),
	.O(clk)
);

/* debug leds */
assign led_o[0] = rst_n_async;
assign led_o[1] = tx_phase_async;
assign led_o[2] = rst_n;
assign led_o[3] = clk;
assign led_o[4] = pll_lock_q; 

// phy tx 
assign led_o[5] = phy_tx_v_o; 
assign led_o[6] = phy_tx_o[0]; 
assign led_o[7] = phy_tx_o[1]; 

// jtag
assign led_o[8] = tck_i; 
assign led_o[9] = tdi_i; 
assign led_o[10] = tms_i; 
assign led_o[11] = tdo_o; 
assign led_o[12] = tdo; 
assign led_o[13] = tdo_en; 

assign led_o[15:14] = 2'd0;

assign unused_o = {4'h0, 1'b1, {7{1'b1}}}; // an, dp, seg

/* switch, okay with bounce */
assign rst_n_async      = switch_i[0];
assign tx_phase_async = switch_i[1];

always @(posedge clk or negedge rst_n_async) begin
	if (~rst_n_async) begin
		pll_lock_q <= 1'b0;
	end else begin
		pll_lock_q <= pll_lock;
	end
end

// sync rst 
sync_rst m_sync_rst(
.clk(clk), 
.rst_n_async_i(rst_n_async), 
.rst_n_o(rst_n)
);

/* deisgn top level */ 
(* MARK_DEBUG = "true" *) wire [1:0] debug_phy_tx;
(* MARK_DEBUG = "true" *) wire       debug_phy_tx_v;
assign debug_phy_tx_v = phy_tx_v_o;
assign debug_phy_tx   = phy_tx_o;



coldbrew #(.PHY_W(2), .HAS_TX_PHASE(0), .DEFAULT_MAC(COLDBREW_MAC)) m_coldbrew(
	.clk(clk), 
	.rst_n(rst_n), 

	.tx_phase_i(1'bX),
	
	.phy_rx_v_i(phy_rx_v_i),
	.phy_rx_err_i(phy_rx_err_i),
	.phy_rx_i(phy_rx_i),

	.phy_tx_v_o(phy_tx_v_o),
	.phy_tx_o(phy_tx_o)
);

(* MARK_DEBUG = "true" *) wire tdo, tdo_en; 
assign tdo_o = tdo & tdo_en; 

localparam UREG_ADDR_W = 4; 
localparam UREG_DATA_W = 16; 

wire [UREG_ADDR_W-1:0] ureg_addr; 
wire [UREG_DATA_W-1:0] ureg_data; 

jtag #(
	.IR_W(3),
	.VERSION_NUM(4'h3),
	.PART_NUM(16'hcafe),
	.MANIFACTURE_ID(11'h6b),// <-- the joke continues 
	.UREG_ADDR_W(UREG_ADDR_W),
	.UREG_DATA_W(UREG_DATA_W)
) m_jtag(
	.tck_i (tck_i), 
	.tms_i (tms_i),
	.tdi_i (tdi_i), 
	.trst_i(~rst_n),
	.tdo_o (tdo), 
	.tdo_en_o(tdo_en),

	.bsc_shift_o  (), 
	.bsc_capture_o(), 
	.bsc_update_o (), 
	.bsc_mode_o   (), 
	.bsc_tdo_i    (1'bX), 

	.sc_en_o (), 
	.sc_tdi_o(), 
	.sc_tdo_i(1'bX), 
	
	.ureg_addr_o(ureg_addr), 
	.ureg_data_i(ureg_data)
);

eth_metrics #(
	.ETH_N(5), 
	.METRIC_N(2),
	.DATA_W(UREG_DATA_W)
)m_eth_metrics(
	.clk(clk), 
	.rst_n(rst_n), 
	.phy_rx_v_i({phy_rx_v_i, 4'b0}),
	.phy_tx_v_i({phy_tx_v_o, 4'b0}), 
	
	.rd_addr_i(ureg_addr),
	.rd_data_o(ureg_data)
);


endmodule
