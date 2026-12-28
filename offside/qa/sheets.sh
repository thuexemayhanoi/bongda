#!/bin/sh
# Draws the contact sheets of this folder again:  sh qa/sheets.sh   (from the folder offside)
s() { node kit/sheet.mjs "qa/$1.jpg" "$2" "$3" "$4" "$5" "$6"; }
s 01_nhan_vat_chinh FCH- 1 8 8 180
s 02_dan_thi_tran_1 FNV- 1 120 12 120; s 03_dan_thi_tran_2 FNV- 121 240 12 120; s 04_dan_thi_tran_3 FNV- 241 320 12 120
s 05_quan_ao FTP- 1 24 12 120; s 06_dang_nguoi_va_toc FMG- 1 34 12 120; s 07_ao_dau FAO- 1 24 12 120; s 08_net_mat FNM- 1 14 14 104
s 09_qua_bong FBG- 1 117 13 112
s 10_dao_cu_1 FDC- 1 200 14 104; s 11_dao_cu_2 FDC- 201 400 14 104; s 12_dao_cu_3 FDC- 401 594 14 104; s 13_do_nen FDN- 1 54 14 104
node kit/setsheet.mjs qa/14_boi_canh_1.jpg FBC- 1 110 8 184 wide; node kit/setsheet.mjs qa/15_boi_canh_2.jpg FBC- 111 220 8 184 wide; node kit/setsheet.mjs qa/16_boi_canh_3.jpg FBC- 221 322 8 184 wide
node kit/setsheet.mjs qa/17_boi_canh_khac_gio.jpg FBV- 1 61 8 184 wide; node kit/setsheet.mjs qa/18_bau_troi.jpg FTR- 1 12 6 240 wide
node kit/strip.mjs qa/19_dong_tac.jpg FDT- 1 60 5 4 74; node kit/strip.mjs qa/20_phep_la_1.jpg FCC- 1 76 3 4 124; node kit/strip.mjs qa/21_phep_la_2.jpg FCC- 77 148 3 4 124
node kit/strip.mjs qa/22_hieu_ung.jpg FHU- 1 30 4 5 74; node kit/strip.mjs qa/23_may_quay.jpg FMC- 1 24 4 3 124
