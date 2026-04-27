1. 娌跨敤 `uni.setStorageSync('selectedSpot', name)` 淇濆瓨閫変腑鏅偣锛涘苟鍦?`Frontend/src/pages/navigation/outdoor.vue` 涓?`Frontend/src/pages/navigation/indoor.vue` 涓姞鍏?`selectedSpotName` 鍙橀噺锛岀敤浜庤鍙栬鏅偣鍚嶄緵鍚庣画閫昏緫浣跨敤銆?
2. 瀹ゅ瀵艰埅椤碉紙`Frontend/src/pages/navigation/outdoor.vue`锛夊湴鍥惧崰浣嶅凡鏇挎崲涓虹湡瀹?Leaflet 鍦板浘锛屼娇鐢?OpenStreetMap 瀹樻柟鐡︾墖锛坄https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png`锛夛紝閫氳繃 uni-app 鏉′欢缂栬瘧浠呭湪 H5 涓?App 绔敓鏁堬紝灏忕▼搴忕缁х画淇濈暀鍘?`.map-texture` 鍗犱綅绗︺€?
3. 褰?`selectedSpotName` 涓虹┖鏃讹紝鍦板浘鑷姩灞呬腑澶╁畨闂紙`39.9055, 116.3976`锛寊oom 15锛夛紱褰?`selectedSpotName` 闈炵┖鏃讹紝鍓嶇閫氳繃 `GET /api/spots/osm?name=...` 鍚戝悗绔姹傝鏅偣鐨?Overpass OSM JSON銆?
4. 鏂板 `Frontend/src/utils/osm-render.ts`锛屽皢 Overpass JSON 鐨?node / way / relation(multipolygon) 娓叉煋涓?Leaflet 鐨?`circleMarker` / `polyline` / `polygon`锛屽苟鎸?`highway` / `building` / `waterway` / `leisure` / `tourism` 绛?tag 鍋氱畝鍗曞垎鑹诧紝甯?`name` 鐨勮绱犻檮 `tooltip`銆?
5. 娓叉煋鍚庤皟鐢?`map.fitBounds(group.getBounds(), { padding: [24, 24], maxZoom: 18 })`锛屼娇鏁翠釜鏅偣鑼冨洿鏄剧ず鍦ㄥ湴鍥捐绐椾腑闂达紝涓旂暐灏忎簬绐楀彛杈圭晫銆傝姹傚け璐ユ垨鏁版嵁鏃犳晥鏃惰嚜鍔ㄥ洖閫€鍒板ぉ瀹夐棬榛樿瑙嗗浘銆?
6. 鍚庣鎺ュ彛濂戠害宸插啓鍏?`Docs/api-spec.md`锛屾湰娆′笉娑夊強鍚庣瀹炵幇銆?
7. 瀹ゅ瀵艰埅椤靛凡琛ラ綈鍔ㄦ€佽捣鐐广€佺粓鐐广€侀€旂粡鐐归€夋嫨娴佺▼锛氭柊澧為€旂粡鐐逛細鐩存帴杩涘叆鍐呴儴鏅偣閫夋嫨椤碉紝鏈€澶?5 涓紱璧风偣鍜岀粓鐐逛笉鍐嶆樉绀哄垹闄ゆ寜閽€?
8. `route-swap` 浠呭湪鍓嶇鍙嶈浆褰撳墠鑺傜偣椤哄簭涓庡凡杩斿洖璺緞缁撴灉锛屼笉閲嶆柊璇锋眰鍚庣锛涘弽杞悗鍚屾閲嶇粯璺嚎 marker 涓庡垎娈靛垪琛ㄣ€?
9. 鍐呴儴鏅偣閫夋嫨椤靛凡鏀逛负浣跨敤褰撳墠 `selectedSpot` 瀵瑰簲鐨?OSM 缂撳瓨鏁版嵁锛屾彁渚涙悳绱€佸巻鍙查€夋嫨鍜屽瓧姣嶇储寮曪紝涓嶅啀娣峰叆 mock 鏅偣銆?
10. 澶栧眰鏅偣閫夋嫨椤典慨澶嶆悳绱㈢姸鎬佸垽鏂紝鎼滅储缁撴灉銆佹棤缁撴灉鍜屽瓧姣嶅垎缁勬樉绀烘寜 `keyword` 姝ｅ父鍒囨崲銆?
11. 鏅偣閫夋嫨椤典釜鎬у寲鎺ㄨ崘鎺ュ彛鏈湡涓嶆彁渚涳紝鎺ㄨ崘鍖哄煙 UI 鏈湡鎺ㄨ繜銆?
