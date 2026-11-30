# NIFTY V33 — D5 high/low and D7 barriers

High, low, range and barrier forecasts are evaluated as uncertainty distributions, with touched levels separated from survivors.

D5 targets official H/Lrelative to previous close/open; suffix H/Luses only buffered-mark-to-future highs/lows plus the officialclose. D7 thresholds are fixed±0.25/0.50/0.75/1.00% of previous close. A reach/cross event is H/Cprev−1≥b or L/Cprev−1≤−b; it does not imply an executable exact-price fill through an opening jump.

| clock | target | model | n | crps | mae | cover80 | width80 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0855 | drawdown | control_joint | 216 | 0.002413 | 0.003309 | 0.824074 | 0.010662 |
| 0855 | drawdown | historical_joint | 216 | 0.002507 | 0.003463 | 0.773148 | 0.009196 |
| 0855 | drawdown | selected_joint | 216 | 0.002425 | 0.003274 | 0.833333 | 0.010971 |
| 0855 | high_open | control_joint | 216 | 0.002088 | 0.002863 | 0.824074 | 0.010848 |
| 0855 | high_open | historical_joint | 216 | 0.002208 | 0.003154 | 0.787037 | 0.009003 |
| 0855 | high_open | selected_joint | 216 | 0.002071 | 0.002793 | 0.833333 | 0.011129 |
| 0855 | high_prev | control_joint | 216 | 0.002455 | 0.003339 | 0.800926 | 0.010955 |
| 0855 | high_prev | historical_joint | 216 | 0.004122 | 0.005539 | 0.666667 | 0.012898 |
| 0855 | high_prev | selected_joint | 216 | 0.002414 | 0.003283 | 0.805556 | 0.011565 |
| 0855 | low_open | control_joint | 216 | 0.002570 | 0.003522 | 0.800926 | 0.010969 |
| 0855 | low_open | historical_joint | 216 | 0.002626 | 0.003641 | 0.750000 | 0.009640 |
| 0855 | low_open | selected_joint | 216 | 0.002586 | 0.003503 | 0.796296 | 0.011327 |
| 0855 | low_prev | control_joint | 216 | 0.002774 | 0.003839 | 0.740741 | 0.011627 |
| 0855 | low_prev | historical_joint | 216 | 0.004594 | 0.006145 | 0.699074 | 0.014654 |
| 0855 | low_prev | selected_joint | 216 | 0.002828 | 0.003901 | 0.740741 | 0.012069 |
| 0855 | range | control_joint | 216 | 0.002495 | 0.003362 | 0.851852 | 0.012463 |
| 0855 | range | historical_joint | 216 | 0.002846 | 0.003955 | 0.754630 | 0.010125 |
| 0855 | range | selected_joint | 216 | 0.002462 | 0.003324 | 0.865741 | 0.012887 |
| 1020 | drawdown | control_joint | 216 | 0.001893 | 0.002657 | 0.875000 | 0.007972 |
| 1020 | drawdown | prefix_only | 216 | 0.001922 | 0.002729 | 0.814815 | 0.006653 |
| 1020 | drawdown | selected_joint | 216 | 0.001938 | 0.002720 | 0.870370 | 0.008258 |
| 1020 | high_open | control_joint | 216 | 0.001206 | 0.001653 | 0.726852 | 0.006274 |
| 1020 | high_open | prefix_only | 216 | 0.001280 | 0.001632 | 0.671296 | 0.004863 |
| 1020 | high_open | selected_joint | 216 | 0.001245 | 0.001672 | 0.731481 | 0.006631 |
| 1020 | high_prev | control_joint | 216 | 0.001206 | 0.001652 | 0.851852 | 0.006272 |
| 1020 | high_prev | prefix_only | 216 | 0.001278 | 0.001631 | 0.796296 | 0.004865 |
| 1020 | high_prev | selected_joint | 216 | 0.001245 | 0.001672 | 0.847222 | 0.006629 |
| 1020 | low_open | control_joint | 216 | 0.001549 | 0.002077 | 0.699074 | 0.006545 |
| 1020 | low_open | prefix_only | 216 | 0.001562 | 0.002115 | 0.638889 | 0.005021 |
| 1020 | low_open | selected_joint | 216 | 0.001595 | 0.002136 | 0.685185 | 0.006936 |
| 1020 | low_prev | control_joint | 216 | 0.001548 | 0.002076 | 0.833333 | 0.006545 |
| 1020 | low_prev | prefix_only | 216 | 0.001561 | 0.002114 | 0.791667 | 0.005022 |
| 1020 | low_prev | selected_joint | 216 | 0.001595 | 0.002135 | 0.819444 | 0.006937 |
| 1020 | range | control_joint | 216 | 0.001941 | 0.002585 | 0.833333 | 0.009458 |
| 1020 | range | prefix_only | 216 | 0.002148 | 0.002992 | 0.777778 | 0.007805 |
| 1020 | range | selected_joint | 216 | 0.001980 | 0.002636 | 0.842593 | 0.009937 |
| 1020 | suffix_high | control_joint | 216 | 0.001741 | 0.002490 | 0.824074 | 0.008651 |
| 1020 | suffix_high | prefix_only | 216 | 0.001867 | 0.002552 | 0.768519 | 0.007189 |
| 1020 | suffix_high | selected_joint | 216 | 0.001781 | 0.002512 | 0.810185 | 0.008982 |
| 1020 | suffix_low | control_joint | 216 | 0.002073 | 0.002865 | 0.828704 | 0.009104 |
| 1020 | suffix_low | prefix_only | 216 | 0.002083 | 0.002888 | 0.787037 | 0.007588 |
| 1020 | suffix_low | selected_joint | 216 | 0.002131 | 0.002946 | 0.796296 | 0.009471 |
| 1500 | drawdown | control_joint | 216 | 0.000333 | 0.000402 | 0.935185 | 0.001343 |
| 1500 | drawdown | prefix_only | 216 | 0.000322 | 0.000402 | 0.902778 | 0.001000 |
| 1500 | drawdown | selected_joint | 216 | 0.000336 | 0.000401 | 0.935185 | 0.001409 |
| 1500 | high_open | control_joint | 216 | 0.000207 | 0.000263 | 0.277778 | 0.000802 |
| 1500 | high_open | prefix_only | 216 | 0.000216 | 0.000265 | 0.212963 | 0.000500 |
| 1500 | high_open | selected_joint | 216 | 0.000207 | 0.000269 | 0.282407 | 0.000863 |
| 1500 | high_prev | control_joint | 216 | 0.000207 | 0.000263 | 0.694444 | 0.000802 |
| 1500 | high_prev | prefix_only | 216 | 0.000216 | 0.000265 | 0.657407 | 0.000500 |
| 1500 | high_prev | selected_joint | 216 | 0.000207 | 0.000269 | 0.699074 | 0.000862 |
| 1500 | low_open | control_joint | 216 | 0.000264 | 0.000313 | 0.296296 | 0.001021 |
| 1500 | low_open | prefix_only | 216 | 0.000249 | 0.000306 | 0.254630 | 0.000656 |
| 1500 | low_open | selected_joint | 216 | 0.000270 | 0.000318 | 0.296296 | 0.001090 |
| 1500 | low_prev | control_joint | 216 | 0.000264 | 0.000313 | 0.731481 | 0.001020 |
| 1500 | low_prev | prefix_only | 216 | 0.000249 | 0.000306 | 0.689815 | 0.000656 |
| 1500 | low_prev | selected_joint | 216 | 0.000270 | 0.000318 | 0.731481 | 0.001090 |
| 1500 | range | control_joint | 216 | 0.000471 | 0.000580 | 0.527778 | 0.001991 |
| 1500 | range | prefix_only | 216 | 0.000460 | 0.000570 | 0.439815 | 0.001241 |
| 1500 | range | selected_joint | 216 | 0.000478 | 0.000590 | 0.537037 | 0.002125 |
| 1500 | suffix_high | control_joint | 216 | 0.000678 | 0.000937 | 0.791667 | 0.003023 |
| 1500 | suffix_high | prefix_only | 216 | 0.000708 | 0.000966 | 0.736111 | 0.002269 |
| 1500 | suffix_high | selected_joint | 216 | 0.000680 | 0.000953 | 0.777778 | 0.003041 |
| 1500 | suffix_low | control_joint | 216 | 0.000774 | 0.001042 | 0.875000 | 0.003524 |
| 1500 | suffix_low | prefix_only | 216 | 0.000788 | 0.001069 | 0.796296 | 0.002855 |
| 1500 | suffix_low | selected_joint | 216 | 0.000777 | 0.001047 | 0.856481 | 0.003630 |
| previous_1815 | drawdown | control_joint | 216 | 0.002471 | 0.003399 | 0.814815 | 0.011131 |
| previous_1815 | drawdown | historical_joint | 216 | 0.002507 | 0.003463 | 0.773148 | 0.009196 |
| previous_1815 | drawdown | selected_joint | 216 | 0.002463 | 0.003340 | 0.819444 | 0.011207 |
| previous_1815 | high_open | control_joint | 216 | 0.002095 | 0.002878 | 0.819444 | 0.010969 |
| previous_1815 | high_open | historical_joint | 216 | 0.002208 | 0.003154 | 0.787037 | 0.009003 |
| previous_1815 | high_open | selected_joint | 216 | 0.002055 | 0.002814 | 0.828704 | 0.010835 |
| previous_1815 | high_prev | control_joint | 216 | 0.004000 | 0.005412 | 0.777778 | 0.015554 |
| previous_1815 | high_prev | historical_joint | 216 | 0.004122 | 0.005539 | 0.666667 | 0.012898 |
| previous_1815 | high_prev | selected_joint | 216 | 0.003926 | 0.005272 | 0.759259 | 0.015406 |
| previous_1815 | low_open | control_joint | 216 | 0.002618 | 0.003569 | 0.782407 | 0.011551 |
| previous_1815 | low_open | historical_joint | 216 | 0.002626 | 0.003641 | 0.750000 | 0.009640 |
| previous_1815 | low_open | selected_joint | 216 | 0.002630 | 0.003592 | 0.805556 | 0.011733 |
| previous_1815 | low_prev | control_joint | 216 | 0.004466 | 0.006109 | 0.796296 | 0.018248 |
| previous_1815 | low_prev | historical_joint | 216 | 0.004594 | 0.006145 | 0.699074 | 0.014654 |
| previous_1815 | low_prev | selected_joint | 216 | 0.004511 | 0.006138 | 0.796296 | 0.017994 |
| previous_1815 | range | control_joint | 216 | 0.002588 | 0.003514 | 0.814815 | 0.012587 |
| previous_1815 | range | historical_joint | 216 | 0.002846 | 0.003955 | 0.754630 | 0.010125 |
| previous_1815 | range | selected_joint | 216 | 0.002472 | 0.003349 | 0.847222 | 0.012497 |

| clock | model | threshold | side | survivor | n | brier | probability | actual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0855 | control_joint | 0.002500 | down | False | 216 | 0.141041 | 0.639178 | 0.625000 |
| 0855 | control_joint | 0.002500 | up | False | 216 | 0.140869 | 0.632342 | 0.620370 |
| 0855 | control_joint | 0.005000 | down | False | 216 | 0.152985 | 0.467683 | 0.486111 |
| 0855 | control_joint | 0.005000 | up | False | 216 | 0.149526 | 0.452564 | 0.425926 |
| 0855 | control_joint | 0.007500 | down | False | 216 | 0.150052 | 0.323025 | 0.347222 |
| 0855 | control_joint | 0.007500 | up | False | 216 | 0.119175 | 0.307834 | 0.314815 |
| 0855 | control_joint | 0.010000 | down | False | 216 | 0.129650 | 0.214554 | 0.231481 |
| 0855 | control_joint | 0.010000 | up | False | 216 | 0.092247 | 0.201407 | 0.185185 |
| 0855 | historical_joint | 0.002500 | down | False | 216 | 0.236988 | 0.593226 | 0.625000 |
| 0855 | historical_joint | 0.002500 | up | False | 216 | 0.238314 | 0.622034 | 0.620370 |
| 0855 | historical_joint | 0.005000 | down | False | 216 | 0.258528 | 0.410030 | 0.486111 |
| 0855 | historical_joint | 0.005000 | up | False | 216 | 0.247281 | 0.395363 | 0.425926 |
| 0855 | historical_joint | 0.007500 | down | False | 216 | 0.241157 | 0.248607 | 0.347222 |
| 0855 | historical_joint | 0.007500 | up | False | 216 | 0.222386 | 0.246600 | 0.314815 |
| 0855 | historical_joint | 0.010000 | down | False | 216 | 0.187454 | 0.153411 | 0.231481 |
| 0855 | historical_joint | 0.010000 | up | False | 216 | 0.153088 | 0.131673 | 0.185185 |
| 0855 | selected_joint | 0.002500 | down | False | 216 | 0.141597 | 0.637930 | 0.625000 |
| 0855 | selected_joint | 0.002500 | up | False | 216 | 0.137377 | 0.633898 | 0.620370 |
| 0855 | selected_joint | 0.005000 | down | False | 216 | 0.156427 | 0.468370 | 0.486111 |
| 0855 | selected_joint | 0.005000 | up | False | 216 | 0.142454 | 0.462692 | 0.425926 |
| 0855 | selected_joint | 0.007500 | down | False | 216 | 0.151110 | 0.326226 | 0.347222 |
| 0855 | selected_joint | 0.007500 | up | False | 216 | 0.113371 | 0.318106 | 0.314815 |
| 0855 | selected_joint | 0.010000 | down | False | 216 | 0.128310 | 0.220812 | 0.231481 |
| 0855 | selected_joint | 0.010000 | up | False | 216 | 0.091865 | 0.211516 | 0.185185 |
| 1020 | control_joint | 0.002500 | down | False | 111 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | control_joint | 0.002500 | down | True | 105 | 0.120817 | 0.253906 | 0.228571 |
| 1020 | control_joint | 0.002500 | up | False | 114 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | control_joint | 0.002500 | up | True | 102 | 0.117985 | 0.225375 | 0.196078 |
| 1020 | control_joint | 0.005000 | down | False | 70 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | control_joint | 0.005000 | down | True | 146 | 0.116349 | 0.208476 | 0.239726 |
| 1020 | control_joint | 0.005000 | up | False | 69 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | control_joint | 0.005000 | up | True | 147 | 0.082121 | 0.214844 | 0.156463 |
| 1020 | control_joint | 0.007500 | down | False | 44 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | control_joint | 0.007500 | down | True | 172 | 0.094490 | 0.160633 | 0.180233 |
| 1020 | control_joint | 0.007500 | up | False | 42 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | control_joint | 0.007500 | up | True | 174 | 0.075195 | 0.169181 | 0.149425 |
| 1020 | control_joint | 0.010000 | down | False | 26 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | control_joint | 0.010000 | down | True | 190 | 0.092398 | 0.109519 | 0.126316 |
| 1020 | control_joint | 0.010000 | up | False | 23 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | control_joint | 0.010000 | up | True | 193 | 0.060205 | 0.117997 | 0.088083 |
| 1020 | prefix_only | 0.002500 | down | False | 111 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | prefix_only | 0.002500 | down | True | 105 | 0.126327 | 0.237426 | 0.228571 |
| 1020 | prefix_only | 0.002500 | up | False | 114 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | prefix_only | 0.002500 | up | True | 102 | 0.129442 | 0.201593 | 0.196078 |
| 1020 | prefix_only | 0.005000 | down | False | 70 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | prefix_only | 0.005000 | down | True | 146 | 0.121580 | 0.191781 | 0.239726 |
| 1020 | prefix_only | 0.005000 | up | False | 69 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | prefix_only | 0.005000 | up | True | 147 | 0.091935 | 0.202461 | 0.156463 |
| 1020 | prefix_only | 0.007500 | down | False | 44 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | prefix_only | 0.007500 | down | True | 172 | 0.096444 | 0.145667 | 0.180233 |
| 1020 | prefix_only | 0.007500 | up | False | 42 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | prefix_only | 0.007500 | up | True | 174 | 0.083980 | 0.152680 | 0.149425 |
| 1020 | prefix_only | 0.010000 | down | False | 26 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | prefix_only | 0.010000 | down | True | 190 | 0.092302 | 0.095539 | 0.126316 |
| 1020 | prefix_only | 0.010000 | up | False | 23 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | prefix_only | 0.010000 | up | True | 193 | 0.063185 | 0.101016 | 0.088083 |
| 1020 | selected_joint | 0.002500 | down | False | 111 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | selected_joint | 0.002500 | down | True | 105 | 0.131186 | 0.262909 | 0.228571 |
| 1020 | selected_joint | 0.002500 | up | False | 114 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | selected_joint | 0.002500 | up | True | 102 | 0.116420 | 0.229665 | 0.196078 |
| 1020 | selected_joint | 0.005000 | down | False | 70 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | selected_joint | 0.005000 | down | True | 146 | 0.116806 | 0.219579 | 0.239726 |
| 1020 | selected_joint | 0.005000 | up | False | 69 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | selected_joint | 0.005000 | up | True | 147 | 0.084295 | 0.219574 | 0.156463 |
| 1020 | selected_joint | 0.007500 | down | False | 44 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | selected_joint | 0.007500 | down | True | 172 | 0.100289 | 0.169013 | 0.180233 |
| 1020 | selected_joint | 0.007500 | up | False | 42 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | selected_joint | 0.007500 | up | True | 174 | 0.080957 | 0.176814 | 0.149425 |
| 1020 | selected_joint | 0.010000 | down | False | 26 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | selected_joint | 0.010000 | down | True | 190 | 0.093274 | 0.118997 | 0.126316 |
| 1020 | selected_joint | 0.010000 | up | False | 23 | 0.000000 | 1.000000 | 1.000000 |
| 1020 | selected_joint | 0.010000 | up | True | 193 | 0.062032 | 0.129028 | 0.088083 |
| 1500 | control_joint | 0.002500 | down | False | 133 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | control_joint | 0.002500 | down | True | 83 | 0.025947 | 0.042545 | 0.024096 |
| 1500 | control_joint | 0.002500 | up | False | 131 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | control_joint | 0.002500 | up | True | 85 | 0.022259 | 0.031847 | 0.035294 |
| 1500 | control_joint | 0.005000 | down | False | 103 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | control_joint | 0.005000 | down | True | 113 | 0.018586 | 0.034292 | 0.017699 |
| 1500 | control_joint | 0.005000 | up | False | 92 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | control_joint | 0.005000 | up | True | 124 | 0.001913 | 0.018870 | 0.000000 |
| 1500 | control_joint | 0.007500 | down | False | 73 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | control_joint | 0.007500 | down | True | 143 | 0.010768 | 0.029447 | 0.013986 |
| 1500 | control_joint | 0.007500 | up | False | 66 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | control_joint | 0.007500 | up | True | 150 | 0.012760 | 0.023594 | 0.013333 |
| 1500 | control_joint | 0.010000 | down | False | 45 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | control_joint | 0.010000 | down | True | 171 | 0.024363 | 0.027138 | 0.029240 |
| 1500 | control_joint | 0.010000 | up | False | 38 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | control_joint | 0.010000 | up | True | 178 | 0.010874 | 0.017315 | 0.011236 |
| 1500 | prefix_only | 0.002500 | down | False | 133 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | prefix_only | 0.002500 | down | True | 83 | 0.026073 | 0.034168 | 0.024096 |
| 1500 | prefix_only | 0.002500 | up | False | 131 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | prefix_only | 0.002500 | up | True | 85 | 0.024907 | 0.021599 | 0.035294 |
| 1500 | prefix_only | 0.005000 | down | False | 103 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | prefix_only | 0.005000 | down | True | 113 | 0.017035 | 0.028173 | 0.017699 |
| 1500 | prefix_only | 0.005000 | up | False | 92 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | prefix_only | 0.005000 | up | True | 124 | 0.001251 | 0.013073 | 0.000000 |
| 1500 | prefix_only | 0.007500 | down | False | 73 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | prefix_only | 0.007500 | down | True | 143 | 0.009216 | 0.021525 | 0.013986 |
| 1500 | prefix_only | 0.007500 | up | False | 66 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | prefix_only | 0.007500 | up | True | 150 | 0.014324 | 0.014818 | 0.013333 |
| 1500 | prefix_only | 0.010000 | down | False | 45 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | prefix_only | 0.010000 | down | True | 171 | 0.023627 | 0.017681 | 0.029240 |
| 1500 | prefix_only | 0.010000 | up | False | 38 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | prefix_only | 0.010000 | up | True | 178 | 0.010335 | 0.012794 | 0.011236 |
| 1500 | selected_joint | 0.002500 | down | False | 133 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | selected_joint | 0.002500 | down | True | 83 | 0.027272 | 0.044945 | 0.024096 |
| 1500 | selected_joint | 0.002500 | up | False | 131 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | selected_joint | 0.002500 | up | True | 85 | 0.022788 | 0.035248 | 0.035294 |
| 1500 | selected_joint | 0.005000 | down | False | 103 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | selected_joint | 0.005000 | down | True | 113 | 0.017440 | 0.036366 | 0.017699 |
| 1500 | selected_joint | 0.005000 | up | False | 92 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | selected_joint | 0.005000 | up | True | 124 | 0.003030 | 0.021862 | 0.000000 |
| 1500 | selected_joint | 0.007500 | down | False | 73 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | selected_joint | 0.007500 | down | True | 143 | 0.011615 | 0.031796 | 0.013986 |
| 1500 | selected_joint | 0.007500 | up | False | 66 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | selected_joint | 0.007500 | up | True | 150 | 0.015883 | 0.029870 | 0.013333 |
| 1500 | selected_joint | 0.010000 | down | False | 45 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | selected_joint | 0.010000 | down | True | 171 | 0.025183 | 0.028829 | 0.029240 |
| 1500 | selected_joint | 0.010000 | up | False | 38 | 0.000000 | 1.000000 | 1.000000 |
| 1500 | selected_joint | 0.010000 | up | True | 178 | 0.010706 | 0.019290 | 0.011236 |
| previous_1815 | control_joint | 0.002500 | down | False | 216 | 0.235181 | 0.606156 | 0.625000 |
| previous_1815 | control_joint | 0.002500 | up | False | 216 | 0.232358 | 0.652850 | 0.620370 |
| previous_1815 | control_joint | 0.005000 | down | False | 216 | 0.255735 | 0.435619 | 0.486111 |
| previous_1815 | control_joint | 0.005000 | up | False | 216 | 0.242440 | 0.462637 | 0.425926 |
| previous_1815 | control_joint | 0.007500 | down | False | 216 | 0.231261 | 0.293837 | 0.347222 |
| previous_1815 | control_joint | 0.007500 | up | False | 216 | 0.207968 | 0.307183 | 0.314815 |
| previous_1815 | control_joint | 0.010000 | down | False | 216 | 0.176364 | 0.202130 | 0.231481 |
| previous_1815 | control_joint | 0.010000 | up | False | 216 | 0.149761 | 0.206163 | 0.185185 |
| previous_1815 | historical_joint | 0.002500 | down | False | 216 | 0.236988 | 0.593226 | 0.625000 |
| previous_1815 | historical_joint | 0.002500 | up | False | 216 | 0.238314 | 0.622034 | 0.620370 |
| previous_1815 | historical_joint | 0.005000 | down | False | 216 | 0.258528 | 0.410030 | 0.486111 |
| previous_1815 | historical_joint | 0.005000 | up | False | 216 | 0.247281 | 0.395363 | 0.425926 |
| previous_1815 | historical_joint | 0.007500 | down | False | 216 | 0.241157 | 0.248607 | 0.347222 |
| previous_1815 | historical_joint | 0.007500 | up | False | 216 | 0.222386 | 0.246600 | 0.314815 |
| previous_1815 | historical_joint | 0.010000 | down | False | 216 | 0.187454 | 0.153411 | 0.231481 |
| previous_1815 | historical_joint | 0.010000 | up | False | 216 | 0.153088 | 0.131673 | 0.185185 |
| previous_1815 | selected_joint | 0.002500 | down | False | 216 | 0.235959 | 0.608127 | 0.625000 |
| previous_1815 | selected_joint | 0.002500 | up | False | 216 | 0.228062 | 0.650861 | 0.620370 |
| previous_1815 | selected_joint | 0.005000 | down | False | 216 | 0.253891 | 0.434932 | 0.486111 |
| previous_1815 | selected_joint | 0.005000 | up | False | 216 | 0.230841 | 0.461914 | 0.425926 |
| previous_1815 | selected_joint | 0.007500 | down | False | 216 | 0.232588 | 0.297779 | 0.347222 |
| previous_1815 | selected_joint | 0.007500 | up | False | 216 | 0.201250 | 0.310963 | 0.314815 |
| previous_1815 | selected_joint | 0.010000 | down | False | 216 | 0.177343 | 0.204807 | 0.231481 |
| previous_1815 | selected_joint | 0.010000 | up | False | 216 | 0.145039 | 0.209925 | 0.185185 |

For intraday, an already reached level has forecast probability 1 in every valid joint scenario. Those rows are reported separately; survivors alone measure new future barrier risk. The raw casebook retains already_touched/survivor flags. Both sides can be touched; their probabilities need not sum to 1. No first-passage ordering or same-minute high-before-low order is invented.

Strike-concentration barriers are a separate secondary experiment with endogenous observed levels and price-distance/IV controls. Their event base rates cannot be substituted for the four fixed-barrier tasks. Close-grid drawdown/upward excursion avoids uncertain within-minute sequencing; source bar-extrema bounds are not misreported as exact realized drawdown.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
