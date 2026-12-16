/* 
Copyright 2023, Julia Desmazes 

Sync async rst signal 
*/
 
module sync_rst #(
	parameter W = 3
)(
    input  wire clk,
    input  wire rst_n_async_i,
    output wire rst_n_o
);
(* ASYNC_REG = "TRUE" *)reg [W-1:0] sync_q;

`ifdef SCL_gf180mcu_fd_sc_mcu9t5v0
wire rst_n_async_fp; 

// credit to Luke for this snippet 
/* verilator lint_off PINMISSING */
(* keep *) gf180mcu_fd_sc_mcu9t5v0__clkbuf_1 m_magic_falsepath_anchor (
	.I (rst_n_async_i),
	.Z (rst_n_async_fp));

/* verilator lint_off SYNCASYNCNET */
gf180mcu_fd_sc_mcu9t5v0__dffrnq_1 m_rst_sync_flop0 (.CLK (clk), .RN (rst_n_async_fp), .D(1'b1),      .Q (sync_q[0]));
gf180mcu_fd_sc_mcu9t5v0__dffrnq_1 m_rst_sync_flop1 (.CLK (clk), .RN (rst_n_async_fp), .D(sync_q[0]), .Q (sync_q[1]));
gf180mcu_fd_sc_mcu9t5v0__dffrnq_1 m_rst_sync_flop2 (.CLK (clk), .RN (rst_n_async_fp), .D(sync_q[1]), .Q (sync_q[2]));
/* verilator lint_on SYNCASYNCNET */
/* verilator lint_on PINMISSING */
`else
always @(posedge clk or negedge rst_n_async_i) begin
  if (~rst_n_async_i) sync_q <= {W{1'b0}};
  else sync_q <= {sync_q[W-2:0], 1'b1};
end
`endif 

assign rst_n_o = sync_q[W-1];
endmodule
