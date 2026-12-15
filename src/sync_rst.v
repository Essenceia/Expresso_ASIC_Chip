/* 
Copyright 2023, Julia Desmazes 

Sync async rst signal 
*/
 
module sync_rst #(
	parameter W = 2
)(
    input  wire clk,
    input  wire rst_n_async_i,
    output wire rst_n_o
);
(* ASYNC_REG = "TRUE" *)reg [W-1:0] sync_q;

always @(posedge clk or negedge rst_n_async_i) begin
  if (~rst_n_async_i) sync_q <= {W{1'b0}};
  else sync_q <= {sync_q[W-2:0], 1'b1};
end

assign rst_n_o = sync_q[W-1];
endmodule
