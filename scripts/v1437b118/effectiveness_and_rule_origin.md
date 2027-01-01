# Ad-block effectiveness of ULTRA on the fixed engine — unchanged by the fix (identical before/after)

## key 1: AdGuard Tracking Protection (filter 3) whole-host rules, sha1-ordered sample of 1500 — a long-tail key (site-specific collectors)
effectiveness hosts=1500 refused=560 pct=37.333333333333336
pipedSample=[ueqkil.bueroplus.de, gtmserver.cykdelic.com, load.dataserver.oficinadasmalas.com.br, first.neutrumbear.com, collect.agambooks.com, stape.whiteknucklestudios.co, edge1.plumber-tools.com, et.university-of-labour.de, server.revestedesign.com.br, load.track.cabralmultimarcas.com.br, metrics.amway.my, gtm.pienissimo.live, sst.shop.rapunzel.de, server.navegalei.com.br, meta-events.run.outsideonline.com, api.gbroyalpalmbeach.com, ss.pekenosec.com, rjlhoi.torch.id, sst.pinadventures.com, server.clickmax.io, opus.2lifecommunities.org, gtm.sheilapolito.com, rain.franzy.com, jnoeyv.jayupet.co.kr, stape.tettu.com.br]

## key 2: AdGuard Ads (filter 1) whole-host rules, all 459 — the mainstream ad-network key (neither key is part of Ultra's set)
effectiveness hosts=459 refused=405 pct=88.23529411764706
pipedSample=[sync.spotim.market, california1955.nl, 1astrjasr.ru, mediapays.info, 1qe.info, audiotouch.info, videotouch88.info, builthuosefor.com, fft.delovoemesto.ru, appcodedark.com, 079301eaff0975107716716fd1cb0dcd.com, a.ava.com.ua, cau1aighae.com, bc-news.net, abqjst.com, weednewspro.com, aglurj.com, adghndou0sdh.ru, 2ad.wtf, a.jurnalu.ru, a.kubik3.ru, ad2.rambler.ru, ad3.rambler.ru, adbn.ru, bannet.fryazino.net]

## lists of the ultra set: whole-host block rules naming YouTube's own hosts (offline scan, 2027-01-02)
Only ads.youtube.com / analytics.youtube.com (ad hosts). NO list names redirector.googlevideo.com or s.youtube.com. The only such rule was the engine's own cover line (FilterEngine.java, the beta72 UBLOCK_HOST_COVER).
Independent keys naming redirector.googlevideo.com or s.youtube.com: 0 of 1757 (key 1 sample + key 2).
