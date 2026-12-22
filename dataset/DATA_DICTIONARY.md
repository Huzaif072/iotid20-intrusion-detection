# IoTID20 data dictionary

Columns: **86** = 83 candidate features + 3 targets (`Label`, `Cat`, `Sub_Cat`). Rows in the full file: **625,783**.

- Statistics come from the **full** CSV, not from the committed sample. `non-finite` counts values that are +/-infinity or missing.
- Descriptions follow CICFlowMeter-style naming and were written for this project. They are not copied from the dataset authors' documentation; verify them before quoting. Time units are those of the capture tool (microseconds in CICFlowMeter).
- Regenerate with `python dataset/make_data_dictionary.py`.

| # | Column | Group | Role | Type | Min | Max | Mean | Distinct | Non-finite | Description |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---|
| 1 | `Flow_ID` | Identification | identifier (removed in the leakage study) | text |  |  |  | 64,064 | 0 | Text key of the flow: the two endpoint IPs, two port numbers and the protocol number joined by '-'. The endpoint order can differ from the Src/Dst columns (observed in the sample). |
| 2 | `Src_IP` | Identification | identifier (removed in the leakage study) | text |  |  |  | 57,985 | 0 | Source IP address. |
| 3 | `Src_Port` | Identification | feature | integer | 0 | 65500 | 35026.2 | 11,205 | 0 | Source port number. |
| 4 | `Dst_IP` | Identification | identifier (removed in the leakage study) | text |  |  |  | 478 | 0 | Destination IP address. |
| 5 | `Dst_Port` | Identification | feature | integer | 0 | 65371 | 16387 | 1,034 | 0 | Destination port number. |
| 6 | `Protocol` | Identification | feature | integer | 0 | 17 | 9.97144 | 3 | 0 | IP protocol number (6 = TCP, 17 = UDP, 0 = HOPOPT). |
| 7 | `Timestamp` | Identification | identifier (removed in the leakage study) | text |  |  |  | 4,304 | 0 | Start time of the flow, text in dd/mm/yyyy hh:mm:ss AM/PM format. |
| 8 | `Flow_Duration` | Volume and rate | feature | integer | 0 | 99984 | 635.423 | 12,670 | 0 | Duration of the flow (capture-tool time unit, microseconds in CICFlowMeter). |
| 9 | `Tot_Fwd_Pkts` | Volume and rate | feature | integer | 0 | 186 | 1.67557 | 116 | 0 | Number of packets in the forward direction. |
| 10 | `Tot_Bwd_Pkts` | Volume and rate | feature | integer | 1 | 560 | 1.46853 | 42 | 0 | Number of packets in the backward direction. |
| 11 | `TotLen_Fwd_Pkts` | Volume and rate | feature | float | 0 | 109846 | 570.739 | 2,479 | 0 | Total payload bytes in forward packets. |
| 12 | `TotLen_Bwd_Pkts` | Volume and rate | feature | float | 0 | 773284 | 929.281 | 2,612 | 0 | Total payload bytes in backward packets. |
| 13 | `Fwd_Pkt_Len_Max` | Packet length | feature | float | 0 | 1464 | 392.49 | 1,156 | 0 | Maximum packet length in the forward direction. |
| 14 | `Fwd_Pkt_Len_Min` | Packet length | feature | float | 0 | 1464 | 348.127 | 1,165 | 0 | Minimum packet length in the forward direction. |
| 15 | `Fwd_Pkt_Len_Mean` | Packet length | feature | float | 0 | 1464 | 373.557 | 2,174 | 0 | Mean packet length in the forward direction. |
| 16 | `Fwd_Pkt_Len_Std` | Packet length | feature | float | 0 | 1032.38 | 28.1611 | 1,614 | 0 | Standard deviation packet length in the forward direction. |
| 17 | `Bwd_Pkt_Len_Max` | Packet length | feature | float | 0 | 1464 | 681.425 | 1,114 | 0 | Maximum packet length in the backward direction. |
| 18 | `Bwd_Pkt_Len_Min` | Packet length | feature | float | 0 | 1460 | 588.665 | 1,191 | 0 | Minimum packet length in the backward direction. |
| 19 | `Bwd_Pkt_Len_Mean` | Packet length | feature | float | 0 | 1460 | 637.107 | 2,619 | 0 | Mean packet length in the backward direction. |
| 20 | `Bwd_Pkt_Len_Std` | Packet length | feature | float | 0 | 1032.38 | 62.9912 | 2,237 | 0 | Standard deviation packet length in the backward direction. |
| 21 | `Flow_Byts/s` | Volume and rate | feature | float | 0 | 4.066e+09 | 1.2437e+07 | 32,050 | 368 | Flow rate in bytes per second. |
| 22 | `Flow_Pkts/s` | Volume and rate | feature | float | 20.0054 | 5e+06 | 78171.3 | 19,969 | 368 | Flow rate in packets per second. |
| 23 | `Flow_IAT_Mean` | Inter-arrival time | feature | float | 0 | 99973 | 483.463 | 21,648 | 0 | Mean time between two consecutive packets of the flow. |
| 24 | `Flow_IAT_Std` | Inter-arrival time | feature | float | 0 | 67901.3 | 63.1369 | 30,780 | 0 | Standard deviation time between two consecutive packets of the flow. |
| 25 | `Flow_IAT_Max` | Inter-arrival time | feature | float | 0 | 99973 | 565.82 | 12,399 | 0 | Maximum time between two consecutive packets of the flow. |
| 26 | `Flow_IAT_Min` | Inter-arrival time | feature | float | 0 | 99973 | 443.103 | 11,041 | 0 | Minimum time between two consecutive packets of the flow. |
| 27 | `Fwd_IAT_Tot` | Inter-arrival time | feature | float | 0 | 99676 | 102.158 | 1,922 | 0 | Total time between forward packets. |
| 28 | `Fwd_IAT_Mean` | Inter-arrival time | feature | float | 0 | 98135 | 52.5155 | 8,377 | 0 | Mean time between two consecutive forward packets. |
| 29 | `Fwd_IAT_Std` | Inter-arrival time | feature | float | 0 | 70374.1 | 27.6892 | 18,278 | 0 | Standard deviation time between two consecutive forward packets. |
| 30 | `Fwd_IAT_Max` | Inter-arrival time | feature | float | 0 | 99600 | 85.0241 | 1,793 | 0 | Maximum time between two consecutive forward packets. |
| 31 | `Fwd_IAT_Min` | Inter-arrival time | feature | float | 0 | 98135 | 34.6793 | 1,196 | 0 | Minimum time between two consecutive forward packets. |
| 32 | `Bwd_IAT_Tot` | Inter-arrival time | feature | float | 0 | 99973 | 516.793 | 12,341 | 0 | Total time between backward packets. |
| 33 | `Bwd_IAT_Mean` | Inter-arrival time | feature | float | 0 | 99973 | 446.965 | 13,557 | 0 | Mean time between two consecutive backward packets. |
| 34 | `Bwd_IAT_Std` | Inter-arrival time | feature | float | 0 | 68998.1 | 28.7907 | 4,674 | 0 | Standard deviation time between two consecutive backward packets. |
| 35 | `Bwd_IAT_Max` | Inter-arrival time | feature | float | 0 | 99973 | 486.705 | 12,223 | 0 | Maximum time between two consecutive backward packets. |
| 36 | `Bwd_IAT_Min` | Inter-arrival time | feature | float | 0 | 99973 | 428.857 | 11,529 | 0 | Minimum time between two consecutive backward packets. |
| 37 | `Fwd_PSH_Flags` | TCP flags | feature | integer | 0 | 0 | 0 | 1 | 0 | Number of times the PSH flag was set in forward packets. |
| 38 | `Bwd_PSH_Flags` | TCP flags | feature | integer | 0 | 1 | 0.0264101 | 2 | 0 | Number of times the PSH flag was set in backward packets. |
| 39 | `Fwd_URG_Flags` | TCP flags | feature | integer | 0 | 0 | 0 | 1 | 0 | Number of times the URG flag was set in forward packets. |
| 40 | `Bwd_URG_Flags` | TCP flags | feature | integer | 0 | 1 | 5.11359e-05 | 2 | 0 | Number of times the URG flag was set in backward packets. |
| 41 | `Fwd_Header_Len` | Volume and rate | feature | integer | 0 | 3832 | 22.4904 | 162 | 0 | Total bytes of headers in the forward direction. |
| 42 | `Bwd_Header_Len` | Volume and rate | feature | integer | 0 | 17920 | 33.7196 | 86 | 0 | Total bytes of headers in the backward direction. |
| 43 | `Fwd_Pkts/s` | Volume and rate | feature | float | 0 | 4e+06 | 50307.3 | 9,533 | 0 | Forward packets per second. |
| 44 | `Bwd_Pkts/s` | Volume and rate | feature | float | 0 | 1e+06 | 27818.1 | 14,179 | 0 | Backward packets per second. |
| 45 | `Pkt_Len_Min` | Packet length | feature | float | 0 | 1460 | 511.646 | 1,240 | 0 | Minimum packet length over the whole flow. |
| 46 | `Pkt_Len_Max` | Packet length | feature | float | 0 | 1464 | 700.089 | 1,122 | 0 | Maximum packet length over the whole flow. |
| 47 | `Pkt_Len_Mean` | Packet length | feature | float | 0 | 1460 | 633.667 | 5,458 | 0 | Mean packet length over the whole flow. |
| 48 | `Pkt_Len_Std` | Packet length | feature | float | 0 | 842.931 | 102.553 | 4,821 | 0 | Standard deviation packet length over the whole flow. |
| 49 | `Pkt_Len_Var` | Packet length | feature | float | 0 | 710533 | 69676.7 | 4,962 | 0 | Variance packet length over the whole flow. |
| 50 | `FIN_Flag_Cnt` | TCP flags | feature | integer | 0 | 1 | 0.000527339 | 2 | 0 | Number of packets with the FIN flag set. |
| 51 | `SYN_Flag_Cnt` | TCP flags | feature | integer | 0 | 1 | 0.092946 | 2 | 0 | Number of packets with the SYN flag set. |
| 52 | `RST_Flag_Cnt` | TCP flags | feature | integer | 0 | 1 | 0.000485791 | 2 | 0 | Number of packets with the RST flag set. |
| 53 | `PSH_Flag_Cnt` | TCP flags | feature | integer | 0 | 1 | 0.0264101 | 2 | 0 | Number of packets with the PSH flag set. |
| 54 | `ACK_Flag_Cnt` | TCP flags | feature | integer | 0 | 1 | 0.530475 | 2 | 0 | Number of packets with the ACK flag set. |
| 55 | `URG_Flag_Cnt` | TCP flags | feature | integer | 0 | 1 | 5.11359e-05 | 2 | 0 | Number of packets with the URG flag set. |
| 56 | `CWE_Flag_Count` | TCP flags | feature | integer | 0 | 1 | 0.000206142 | 2 | 0 | Count for the congestion-window flag. The file names it CWE; in CICFlowMeter this column is the CWR flag. |
| 57 | `ECE_Flag_Cnt` | TCP flags | feature | integer | 0 | 1 | 6.71159e-05 | 2 | 0 | Number of packets with the ECE flag set. |
| 58 | `Down/Up_Ratio` | Volume and rate | feature | float | 0 | 14 | 0.364652 | 15 | 0 | Ratio of backward (download) to forward (upload) traffic. |
| 59 | `Pkt_Size_Avg` | Packet length | feature | float | 0 | 2190 | 915.246 | 5,327 | 0 | Average packet size in the flow. |
| 60 | `Fwd_Seg_Size_Avg` | Packet length | feature | float | 0 | 1464 | 373.557 | 2,141 | 0 | Average segment size in the forward direction. |
| 61 | `Bwd_Seg_Size_Avg` | Packet length | feature | float | 0 | 1460 | 637.107 | 2,583 | 0 | Average segment size in the backward direction. |
| 62 | `Fwd_Byts/b_Avg` | Bulk transfer | feature | integer | 0 | 0 | 0 | 1 | 0 | Average bytes per bulk in the forward direction. |
| 63 | `Fwd_Pkts/b_Avg` | Bulk transfer | feature | integer | 0 | 0 | 0 | 1 | 0 | Average packets per bulk in the forward direction. |
| 64 | `Fwd_Blk_Rate_Avg` | Bulk transfer | feature | integer | 0 | 0 | 0 | 1 | 0 | Average bulk rate in the forward direction. |
| 65 | `Bwd_Byts/b_Avg` | Bulk transfer | feature | integer | 0 | 0 | 0 | 1 | 0 | Average bytes per bulk in the backward direction. |
| 66 | `Bwd_Pkts/b_Avg` | Bulk transfer | feature | integer | 0 | 0 | 0 | 1 | 0 | Average packets per bulk in the backward direction. |
| 67 | `Bwd_Blk_Rate_Avg` | Bulk transfer | feature | integer | 0 | 0 | 0 | 1 | 0 | Average bulk rate in the backward direction. |
| 68 | `Subflow_Fwd_Pkts` | Subflow | feature | integer | 0 | 186 | 1.67557 | 116 | 0 | Average packets per subflow, forward direction. |
| 69 | `Subflow_Fwd_Byts` | Subflow | feature | integer | 0 | 109846 | 570.739 | 2,479 | 0 | Average bytes per subflow, forward direction. |
| 70 | `Subflow_Bwd_Pkts` | Subflow | feature | integer | 1 | 560 | 1.46853 | 42 | 0 | Average packets per subflow, backward direction. |
| 71 | `Subflow_Bwd_Byts` | Subflow | feature | integer | 0 | 773284 | 929.281 | 2,612 | 0 | Average bytes per subflow, backward direction. |
| 72 | `Init_Fwd_Win_Byts` | TCP window | feature | integer | -1 | -1 | -1 | 1 | 0 | Bytes in the initial TCP window, forward direction. |
| 73 | `Init_Bwd_Win_Byts` | TCP window | feature | integer | -1 | 65535 | 5880.92 | 3,616 | 0 | Bytes in the initial TCP window, backward direction. |
| 74 | `Fwd_Act_Data_Pkts` | Packet length | feature | integer | 0 | 186 | 1.50991 | 116 | 0 | Forward packets that carry at least one byte of payload. |
| 75 | `Fwd_Seg_Size_Min` | Packet length | feature | integer | 0 | 0 | 0 | 1 | 0 | Minimum segment size observed in the forward direction. |
| 76 | `Active_Mean` | Active / idle time | feature | float | 0 | 9044.62 | 3.76441 | 1,950 | 0 | Mean time the flow was active before going idle. |
| 77 | `Active_Std` | Active / idle time | feature | float | 0 | 8598.66 | 0.353385 | 1,264 | 0 | Standard deviation time the flow was active before going idle. |
| 78 | `Active_Max` | Active / idle time | feature | float | 0 | 26785 | 4.24873 | 1,346 | 0 | Maximum time the flow was active before going idle. |
| 79 | `Active_Min` | Active / idle time | feature | float | 0 | 6659 | 3.46216 | 1,207 | 0 | Minimum time the flow was active before going idle. |
| 80 | `Idle_Mean` | Active / idle time | feature | float | 0 | 99973 | 502.504 | 17,905 | 0 | Mean time the flow was idle before becoming active. |
| 81 | `Idle_Std` | Active / idle time | feature | float | 0 | 67071.9 | 52.404 | 24,210 | 0 | Standard deviation time the flow was idle before becoming active. |
| 82 | `Idle_Max` | Active / idle time | feature | float | 0 | 99973 | 561.541 | 11,956 | 0 | Maximum time the flow was idle before becoming active. |
| 83 | `Idle_Min` | Active / idle time | feature | float | 0 | 99973 | 467.264 | 10,872 | 0 | Minimum time the flow was idle before becoming active. |
| 84 | `Label` | Target | target (never a predictor) | text |  |  |  | 2 | 0 | Binary class: Normal or Anomaly. |
| 85 | `Cat` | Target | target (never a predictor) | text |  |  |  | 5 | 0 | Attack category: Normal, DoS, Mirai, MITM ARP Spoofing or Scan. |
| 86 | `Sub_Cat` | Target | target (never a predictor) | text |  |  |  | 9 | 0 | Attack sub-category (9 classes, for example Mirai-UDP Flooding). |

## Target classes (full file)

**Label**

| Value | Rows |
|---|---:|
| Anomaly | 585,710 |
| Normal | 40,073 |

**Cat**

| Value | Rows |
|---|---:|
| Mirai | 415,677 |
| Scan | 75,265 |
| DoS | 59,391 |
| Normal | 40,073 |
| MITM ARP Spoofing | 35,377 |

**Sub_Cat**

| Value | Rows |
|---|---:|
| Mirai-UDP Flooding | 183,554 |
| Mirai-Hostbruteforceg | 121,181 |
| DoS-Synflooding | 59,391 |
| Mirai-HTTP Flooding | 55,818 |
| Mirai-Ackflooding | 55,124 |
| Scan Port OS | 53,073 |
| Normal | 40,073 |
| MITM ARP Spoofing | 35,377 |
| Scan Hostport | 22,192 |

