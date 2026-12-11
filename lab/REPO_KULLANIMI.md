# Konuşmada kullanılması istenen repolar ve bu projedeki yerleri

| Repo / beceri | Bu projede nasıl kullanılıyor | Durum |
|---|---|---|
| andrej-karpathy-skills (karpathy-guidelines) | Küçük, cerrahi değişiklikler; her modül tek iş; varsayımlar dosya başında yazılı (broker.py dolum varsayımı) | uygulanıyor |
| obra/superpowers · test-driven-development | broker, stratejiler, TV istemcisi için birim testleri (17 test) | uygulanıyor |
| obra/superpowers · systematic-debugging | `post()` düzenlemesinde kırılan istek satırı: önce tekrar üretildi, sonra yakalayan test yazıldı (lab/test_tv.py) | uygulandı |
| obra/superpowers · verification-before-completion | Her commit öncesi: pytest + ruff + bandit + sır taraması çıktısı görülmeden "bitti" denmez | uygulanıyor |
| obra/superpowers · brainstorming / writing-plans | ATLAS-HK 5 katmanlı tasarım ve varyant listesi (docs/raporlar) | uygulandı |
| obra/superpowers · requesting-code-review / dispatching-parallel-agents | ATLAS kodunun 7 parçalık satır satır incelemesi (docs/atlas-inceleme) | uygulandı |
| addyosmani/agent-skills · spec-driven-development | lab/DENEMELER.md: varyantlar ve başarı ölçütü canlı veri gelmeden önce yazıldı | uygulanıyor |
| addyosmani/agent-skills · incremental-implementation | broker → stratejiler → döngü, her dilim test edilip işletildi | uygulanıyor |
| addyosmani/agent-skills · security-and-hardening | Ağ istemcisi yalnızca iki sabit TradingView adresine gider; başka adres reddedilir (testli) | uygulanıyor |
| addyosmani/agent-skills · performance-optimization | Tek POST ile 100 parite × 20 alan; görüntüler saatlik gzip | uygulanıyor |
| addyosmani/agent-skills · code-simplification, doubt-driven-development | Her yeni varyant öncesi "maliyet sonrası neden kazansın?" sorusu; rastgele kontroller bunun için | uygulanıyor |
| trailofbits · property-based-testing | lab/test_broker_properties.py (Hypothesis): komisyon matematiği, MAE ≤ MFE, max açık pozisyon | uygulanıyor |
| trailofbits · sharp-edges, variant-analysis, differential-review | ATLAS'ta bulunan hataların (kayma kapısının stop'u engellemesi, cüzdan çapında satış) yeni kodda tekrar etmediğinin kontrolü | uygulandı |
| trailofbits · mutation-testing | Testlerin gücünü ölçmek için sıradaki adım (mutmut) | sırada |
| cloudflare security-audit | Repo sır taraması; atlas_config.json'daki anahtarlar repoya girmedi | uygulandı |
| 100x-engineer-skill (100x CLI v0.1.8) | Rapor/pano prototipi ve bağımsız "judge" turu: ilk sonuç raporu çıktığında | sırada |
| Ghidra 12.2 (headless) | Ticaret mantığında kullanım yeri yok; derlenmiş üçüncü taraf bot/kütüphane incelemek gerekirse | kurulu, beklemede |
| Heretic (Qwen3-4B) | Ticaret kararında kullanılmıyor (dil modeli, sayısal sinyal değil). İleride haber/duygu notlarını yerel modelle özetlemek için aday | Colab'da, beklemede |
| 100 repoluk araştırma listesi | hftbacktest/nautilus (kuyruk modeli fikri → paper_engine/execsim), freqtrade (koruma/cooldown fikri), mlfinlab (Deflated Sharpe) | fikir kaynağı |

Not: Ghidra ve Heretic'i zorla kullanmak sonuçları iyileştirmez, bu yüzden "beklemede" yazıldı. Yeri geldiğinde devreye girecekler.
