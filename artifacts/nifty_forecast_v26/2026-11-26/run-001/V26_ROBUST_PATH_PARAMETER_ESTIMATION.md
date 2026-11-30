# V26 — Robust path parameter estimation

Persistent daily-location uncertainty explains most of V25's large directional probability spread. Across the same six origins,location-only probability SD is13.08percentagepoints weekly/20.50monthly,versus1.79/1.72 for volatility-only. Original joint coefficient/GJR spread reproduces12.11/19.52points. GJR uncertainty matters more for expansion probability: monthly expansion SD is7.75points for volatility-only versus1.26points for location-only. Range remains sensitive to both: monthly range-mean CV is11.96% for location-only and8.74% for volatility-only. Persistent drift accumulates approximately with horizon while innovation scale grows closer to its square root; this provides a mechanism for long-horizon directional parameter sensitivity,not a new predictive relationship.

The six fixed V25 representative origins separate location,volatility and transition-parameter uncertainty rather than treating all parameter draws as one effect. Each sampled coefficient/GJR/VAR state persists for a complete21-session path. Common1024 shocks per draw isolate parameter spread. Existing16 V25 coefficient/GJR draws are reused exactly for attribution; new A-only draws refit five-session blocks of fully observed state transitions. These six selected historical origins are sensitivity checks,not estimates of population uncertainty or additional validation.

| horizon | model | positive_probability_sd | expansion_probability_sd | range_tail_probability_sd | range_mean_cv | volatility_mean_cv |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | V25_location_and_GJR | 0.121148304 | 0.048266454 | 0.068619069 | 0.121849010 | 0.122240773 |
| 5 | VAR_daily_coefficient_only | 0.089104591 | 0.004186491 | 0.021452558 | 0.027957699 | 0.016337845 |
| 5 | VAR_transition_deterministic_features | 0.008954345 | 0.000541667 | 0.002478033 | 0.002567367 | 0.001406855 |
| 5 | VAR_transition_only | 0.009982816 | 0.000883598 | 0.002404326 | 0.002582454 | 0.001415743 |
| 5 | location_only | 0.130831794 | 0.004962863 | 0.021694450 | 0.034147201 | 0.023591509 |
| 5 | shrunk_location_and_GJR | 0.037180060 | 0.048378646 | 0.069814350 | 0.124548774 | 0.124196359 |
| 5 | volatility_only | 0.017926705 | 0.048557616 | 0.072132254 | 0.126878674 | 0.125810071 |
| 5 | zero_location_volatility_only | 0.010203455 | 0.048024565 | 0.074916189 | 0.132221206 | 0.129623649 |
| 21 | V25_location_and_GJR | 0.195188957 | 0.081634101 | 0.107036457 | 0.116560515 | 0.094288915 |
| 21 | VAR_daily_coefficient_only | 0.135187940 | 0.007469944 | 0.062372865 | 0.065080723 | 0.011764901 |
| 21 | VAR_transition_deterministic_features | 0.020411912 | 0.001507113 | 0.008294836 | 0.008544126 | 0.001279535 |
| 21 | VAR_transition_only | 0.020155144 | 0.002242799 | 0.009914657 | 0.010670659 | 0.001748617 |
| 21 | location_only | 0.204992958 | 0.012600035 | 0.115753682 | 0.119588789 | 0.024201402 |
| 21 | shrunk_location_and_GJR | 0.054239267 | 0.077980015 | 0.056933226 | 0.080792906 | 0.095175963 |
| 21 | volatility_only | 0.017207018 | 0.077494457 | 0.056746972 | 0.087393367 | 0.097337677 |
| 21 | zero_location_volatility_only | 0.011251948 | 0.075723947 | 0.069185218 | 0.102849581 | 0.100677845 |

Probability SDs use probability units,multiply by100 for percentage points. Risk mean CVs are relative dispersion and cannot be directly subtracted from probability SD. Comparing positive-return,expansion and range-tail probability SDs provides a common probability scale. Location-only draws isolate persistent daily drift; volatility-only draws fix location; zero-location volatility mixtures remove drift sensitivity; shrinkage uses fixed25%sampled/75%original location. VAR coefficient draws allow daily location to react to simulated states; A-only draws hold the original conditional innovation library; deterministic-feature variants remove future external innovations but retain return innovations. Neither holds actual future observations.

| horizon | model | brier | crps | range_crps | rv_mae | expansion_brier | efficiency_crps | variance_concentration_crps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | V25_location_and_GJR | 0.220083879 | 0.010244727 | 0.005995207 | 0.036080839 | 0.024856719 | 0.136020783 | 0.085404875 |
| 5 | VAR_daily_coefficient_only | 0.212464937 | 0.009791876 | 0.004043387 | 0.018891391 | 0.017945389 | 0.135179751 | 0.086928086 |
| 5 | VAR_transition_deterministic_features | 0.214036078 | 0.009775758 | 0.003955932 | 0.018482984 | 0.017030455 | 0.132046083 | 0.087081959 |
| 5 | VAR_transition_only | 0.214773858 | 0.009745260 | 0.003964467 | 0.018602592 | 0.017555881 | 0.132872044 | 0.087048888 |
| 5 | location_only | 0.216454836 | 0.009748852 | 0.003966670 | 0.020281908 | 0.017290037 | 0.140274960 | 0.087764860 |
| 5 | shrunk_location_and_GJR | 0.219315650 | 0.010188260 | 0.005869473 | 0.034828058 | 0.024370384 | 0.132860838 | 0.085924142 |
| 5 | volatility_only | 0.219154327 | 0.010211528 | 0.005871430 | 0.034809246 | 0.024336639 | 0.132966672 | 0.086027199 |
| 5 | zero_location_volatility_only | 0.253496835 | 0.009982555 | 0.005659924 | 0.033106227 | 0.024582214 | 0.121679109 | 0.086210308 |
| 21 | V25_location_and_GJR | 0.254204104 | 0.024264183 | 0.028304817 | 0.034721210 | 0.260462213 | 0.144262388 | 0.027754719 |
| 21 | VAR_daily_coefficient_only | 0.320641376 | 0.026223354 | 0.021621828 | 0.022786879 | 0.202788195 | 0.141308888 | 0.024834791 |
| 21 | VAR_transition_deterministic_features | 0.334700872 | 0.026979650 | 0.021359321 | 0.022533047 | 0.198763567 | 0.142001988 | 0.024894222 |
| 21 | VAR_transition_only | 0.341294449 | 0.026980709 | 0.021017515 | 0.022343679 | 0.199547982 | 0.142057696 | 0.025034661 |
| 21 | location_only | 0.254706103 | 0.024049631 | 0.024560974 | 0.024245111 | 0.175676641 | 0.148710305 | 0.025415562 |
| 21 | shrunk_location_and_GJR | 0.281375188 | 0.025550588 | 0.027423897 | 0.033881172 | 0.256206339 | 0.144316787 | 0.028448298 |
| 21 | volatility_only | 0.287853461 | 0.026389343 | 0.027709561 | 0.033919450 | 0.255422169 | 0.149362880 | 0.028439552 |
| 21 | zero_location_volatility_only | 0.249387036 | 0.024928300 | 0.023242336 | 0.032144857 | 0.252045597 | 0.132611641 | 0.029697116 |

Lower parameter dispersion does not establish improved accuracy. Fixed75%origin/25%sampled location shrinkage reduces the monthly probability SD to5.42points,but on these six origins its mixture Brier worsens from0.254204 to0.281375 and CRPS from0.024264 to0.025551. The origin estimate itself can be wrong; reducing spread around it can increase overconfidence. Zero-location volatility mixture has Brier0.249387/CRPS0.024928 on this subset. These small-panel scores cannot replace the original217-origin comparisons.

All96 original V25 parameter-path supports reproduce byte-for-byte before new attribution. Numerical sensitivity uses three VAR/joint-residual arms,1024/4096/16384draws and two independent seeds on the same six origins,with exact weighted finite endpoint/geometry calculations. More simulated draws do not create more market data.

| horizon | model | draws | brier | crps | range_crps | rv_mae |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | independent_state_innovations | 1024 | 0.222735405 | 0.009832087 | 0.003945423 | 0.020246512 |
| 5 | independent_state_innovations | 4096 | 0.221972764 | 0.009748072 | 0.003919127 | 0.020056587 |
| 5 | independent_state_innovations | 16384 | 0.221679629 | 0.009716641 | 0.003935154 | 0.019847694 |
| 5 | unchanged_VAR | 1024 | 0.223362048 | 0.009842367 | 0.003925513 | 0.020226504 |
| 5 | unchanged_VAR | 4096 | 0.220646088 | 0.009750080 | 0.003902342 | 0.020056745 |
| 5 | unchanged_VAR | 16384 | 0.220833023 | 0.009714141 | 0.003921683 | 0.019837894 |
| 5 | zero_location_joint_GJR | 1024 | 0.251774470 | 0.009500686 | 0.003922481 | 0.020612043 |
| 5 | zero_location_joint_GJR | 4096 | 0.251216282 | 0.009477923 | 0.003896885 | 0.020436959 |
| 5 | zero_location_joint_GJR | 16384 | 0.248913631 | 0.009418870 | 0.003894544 | 0.020224890 |
| 21 | independent_state_innovations | 1024 | 0.328788519 | 0.026354520 | 0.020441924 | 0.022088698 |
| 21 | independent_state_innovations | 4096 | 0.329173540 | 0.026487947 | 0.020722189 | 0.022361316 |
| 21 | independent_state_innovations | 16384 | 0.330556770 | 0.026578422 | 0.020748989 | 0.022238271 |
| 21 | unchanged_VAR | 1024 | 0.332722425 | 0.026370042 | 0.020577809 | 0.022123165 |
| 21 | unchanged_VAR | 4096 | 0.329606881 | 0.026595798 | 0.020761330 | 0.022356264 |
| 21 | unchanged_VAR | 16384 | 0.333714364 | 0.026702982 | 0.020788980 | 0.022236715 |
| 21 | zero_location_joint_GJR | 1024 | 0.253286282 | 0.024504314 | 0.019750456 | 0.023359074 |
| 21 | zero_location_joint_GJR | 4096 | 0.255819216 | 0.024782190 | 0.019935628 | 0.023649757 |
| 21 | zero_location_joint_GJR | 16384 | 0.259709043 | 0.024841368 | 0.019934746 | 0.023557326 |

[Parameter experiment contract](uncertainty/contract.json) · [Every parameter state](uncertainty/parameter-states.json) · [Complete endpoint laws](uncertainty/endpoint-laws.npz) · [Per-origin parameter spreads](uncertainty/parameter-spread-by-origin.csv) · [All numerical checks](uncertainty/numerical-cases.csv.gz) · [Numerical recipes](uncertainty/numerical-recipes.json) · [Exact V25 replay](uncertainty/v25-exact-replay.json)
