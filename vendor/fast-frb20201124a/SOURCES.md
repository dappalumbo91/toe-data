# FAST FRB 20201124A burst table (Xu et al. 2022)

Source: H. Xu et al., "A fast radio burst source at a complex magnetized site in a barred galaxy", Nature 609, 685 (2022),
arXiv:2111.11764. Data page https://psr.pku.edu.cn/index.php/publications/frb20201124a/ ("Bursts Info and waiting time"), also
figshare doi:10.6084/m9.figshare.19688818 (CC BY 4.0, "All parameters and waiting time of the 1863 bursts from repeating FRB
20201124A detected by ... FAST during April and May, 2021").

| file | link | sha256 |
|---|---|---|
| `burst-info_and_waiting-time.zip` (original, 118,093 bytes, not committed) | https://psr.pku.edu.cn/upload/FRB20201124A_Pub1/burst-info_and_waiting-time.zip | `98bb29f81ff5adfbc265f82223b9c9ee8b1fcb99135810055d561c84b1861e39` |
| `FRB20201124A_2021AprMay_FAST_BurstInfo.txt` (in the zip) | | `0c3881223009eb0f83d676d70ea56ce5aa5d71fa26e678b501b147f1089e69f0` |
| `FRB20201124A_2021AprMay_FAST_WaitingTime.txt` (in the zip) | | `5a4a0f4949fcc1f48e9a45d2fce28b39c9ba44b2300fe37dd25d0af233b2792d` |
| `FRB20201124A_2021AprMay_FAST_BurstInfo.txt.gz` (committed, `gzip -9 -n`, text unchanged) | | `eaf3053fdbc8764aef1cdb75f161eb78c40f1d326a4036cb6ebeb777249adf49` |
| `FRB20201124A_2021AprMay_FAST_WaitingTime.txt.gz` (committed, `gzip -9 -n`, text unchanged) | | `977529283facd9a6b7a378e6ee2110632d48867d386d80663043a80c2b437d6f` |

Download steps: `curl -L -o burst-info_and_waiting-time.zip <link>; unzip burst-info_and_waiting-time.zip; gzip -9 -n -c <txt> > <txt>.gz`.
The column definitions are printed in the file header (BAT @1500 MHz, S/N, peak flux, fluence, equivalent width, bandwidth, DM,
RM, polarization, scintillation). Used only by `frb_flow/` and `symreg/` (report-only hypothesis tests); not a ledger input. symreg reads this table in place (no new data fetched; config symreg/configs/pilot_fast_v1.json pins the BurstInfo sha256).
