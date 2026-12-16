/* 
Copyright 2026, Julia Desmazes 

Probe Eth interface metrics.

This code was written by a human, authorization is explicitly not 
granted to use it to train any model.
*/
`default_nettype none

module eth_metrics #(
	parameter ETH_N = 5,
	localparam METRIC_N = 2, // number of metrics per eth interface
	localparam ADDR_W = $clog2(ETH_N * METRIC_N),
	localparam DATA_W = 16
)(
	input wire clk, 
	input wire rst_n, 

	// eth interfaces 
	input wire [ETH_N-1:0] phy_rx_v_i, 
	input wire [ETH_N-1:0] phy_tx_v_i,

	// debug probe interfaces
	input wire [ADDR_W-1:0] rd_addr_i, 
	output reg [DATA_W-1:0] rd_data_o 
);

// flop inputs to not creat timing issues with ports
localparam DELAY_W = 3;

reg [DELAY_W-1:0] phy_rx_v_q[ETH_N-1:0]; 
reg [DELAY_W-1:0] phy_tx_v_q[ETH_N-1:0]; 

wire [ETH_N-1:0] phy_rx_v_first;
wire [ETH_N-1:0] phy_tx_v_first;

reg [DATA_W-1:0] phy_rx_rec_q[ETH_N-1:0];// received  
reg [DATA_W-1:0] phy_tx_sent_q[ETH_N-1:0]; 


genvar i; 
generate

for(i=0; i < ETH_N; i=i+1) begin: g_phy_iter

always @(posedge clk) begin
	if (~rst_n) begin
		phy_rx_v_q[i]    <= {DELAY_W{1'b0}};
		phy_tx_v_q[i]    <= {DELAY_W{1'b0}};
		phy_rx_rec_q[i]  <= {DATA_W{1'b0}};
		phy_tx_sent_q[i] <= {DATA_W{1'b0}};
	end else begin
		phy_rx_v_q[i]    <= {phy_rx_v_q[i][DELAY_W-2:0], phy_rx_v_i[i]};
		phy_tx_v_q[i]    <= {phy_tx_v_q[i][DELAY_W-2:0], phy_tx_v_i[i]};
		phy_rx_rec_q[i]  <= phy_rx_rec_q[i]  + {{DATA_W-1{1'b0}}, phy_rx_v_first[i]};
		phy_tx_sent_q[i] <= phy_tx_sent_q[i] + {{DATA_W-1{1'b0}}, phy_tx_v_first[i]};
	end
end
assign phy_rx_v_first[i] = ~phy_rx_v_q[i][DELAY_W-1] & phy_rx_v_q[i][DELAY_W-2];
assign phy_tx_v_first[i] = ~phy_tx_v_q[i][DELAY_W-1] & phy_tx_v_q[i][DELAY_W-2];

end // for
endgenerate

always @(*) begin
	case(rd_addr_i)
		// eth0
		4'd0: rd_data_o = phy_rx_rec_q[0]; 	
		4'd1: rd_data_o = phy_tx_sent_q[0]; 
		// eth1 	
		4'd2: rd_data_o = phy_rx_rec_q[1]; 	
		4'd3: rd_data_o = phy_tx_sent_q[1]; 
		// eth2	
		4'd4: rd_data_o = phy_rx_rec_q[2]; 	
		4'd5: rd_data_o = phy_tx_sent_q[2];	
		// eth3 	
		4'd6: rd_data_o = phy_rx_rec_q[3]; 	
		4'd7: rd_data_o = phy_tx_sent_q[3];		
		// eth4	
		4'd8: rd_data_o = phy_rx_rec_q[4]; 	
		4'd9: rd_data_o = phy_tx_sent_q[4];

		default: rd_data_o = {DATA_W{1'b1}}; 
	endcase
end
 

endmodule 
 
