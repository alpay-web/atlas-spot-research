# -*- coding: utf-8 -*-
# Atlas Enterprise AI Algo-Trading Suite - Score Engine (MTF) Trading Bot
# v10.53.95.4: Tüm Hardcoded Değerler UI'den Ayarlanabilir
#
# ═══════════════════════════════════════════════════════════════════════════════
# 🆕 v95.4 FIX: TÜM HARDCODED DEĞERLER ARTIK UI'DEN AYARLANABİLİR
# ═══════════════════════════════════════════════════════════════════════════════
#
# YENİ UI SLIDER'LAR (Gelişmiş Skor Ayarları expander'ında):
#   - entry_offset: ENTRY = min_score + offset (eskiden +10 sabit)
#   - strong_entry_threshold: STRONG_ENTRY eşiği (eskiden 90 sabit)
#   - weak_offset: WEAK gösterimi offset (eskiden -15 sabit)
#   - near_miss_distance: Near miss mesafesi (eskiden -5 sabit)
#   - size_mult_strong: STRONG pozisyon çarpanı (eskiden 1.5 sabit)
#   - size_mult_entry: ENTRY pozisyon çarpanı (eskiden 1.0 sabit)
#   - size_mult_weak: WEAK pozisyon çarpanı (eskiden 0.7 sabit)
#
# DEĞİŞİKLİKLER:
#   - calculate_confluence_score: settings'den tüm değerler okunuyor
#   - scoring_settings: yeni parametreler eklendi
#   - UI panelleri: session_state'ten dinamik değerler
#   - Near miss kontrolü: near_miss_distance kullanıyor
#   - WEAK gösterimi: weak_offset kullanıyor
#
# ═══════════════════════════════════════════════════════════════════════════════
# 🔧 v95.3 FIX: HARDCODED EŞİK DEĞERLERİ KALDIRILDI (score >= 80 → dinamik)
# ═══════════════════════════════════════════════════════════════════════════════
#
# PROBLEM:
#   - should_reentry() SQLite'da status='stopped' yapıyordu
#   - _restore_ready_status() RAM'deki _tracking dict'i güncelliyordu (SQLite'a yazmıyordu!)
#   - Filtre başarısız olunca status SQLite'da 'stopped' kalıyordu
#   - Sonraki döngüde should_reentry() False dönüyordu → RE-ENTRY ASLA YAPILMIYORDU!
#
# ÇÖZÜM:
#   - _restore_ready_status() artık SQLite'a yazıyor
#   - Filtre başarısız olunca status='ready_reentry' geri alınıyor
#   - Sonraki döngüde tekrar denenebilir
#
# ═══════════════════════════════════════════════════════════════════════════════
# 🔧 v95 YENİ: LWM Re-entry'de UI BUY Sinyali Kontrolü
# ═══════════════════════════════════════════════════════════════════════════════
# 
# ✅ YENİ ÖZELLİK:
#   - LWM Re-entry filtreleri içine "UI BUY Sinyali Filtresi" eklendi
#   - Watchlist'teki "Sinyal" sütununda BUY görünmüyorsa re-entry engellenir
#   - UI'deki sinyal değeri _GLOBAL_DATA_STORE["ui_signals"][symbol]'a kaydedilir
#   - Default: AÇIK (önerilen ayar)
#
# KULLANIM:
#   Sol Panel → LWM Re-entry Ayarları → Re-entry'de Global Filtreleri Kullan
#   → 🎯 UI BUY Sinyali Filtresi (checkbox)
#
# ═══════════════════════════════════════════════════════════════════════════════
# 🔧 v75 BÜYÜK GÜNCELLEME: Backtest v39 OPTİMAL Parametreler (Aşama 21-38)
# ═══════════════════════════════════════════════════════════════════════════════
# 
# 🏆 OPTİMİZASYON SONUÇLARI (AVAXUSDT 180 gün):
#   - Getiri: +274% → +335% (+22.2%)
#   - Win Rate: 76.9% → 83.1% (+6.2%)
#   - Profit Factor: 19.07 → 30.96 (+62.3%)
#
# v75 DEĞİŞİKLİKLER (OPTİMİZE):
# ┌─────────────────────────────┬──────────┬──────────┐
# │ Parametre                   │ ESKİ     │ YENİ     │
# ├─────────────────────────────┼──────────┼──────────┤
# │ Momentum Filter             │ KAPALI   │ AÇIK     │
# │ LWM Re-entry                │ KAPALI   │ AÇIK     │
# │ SELL Sonrası LWM Re-entry   │ KAPALI   │ AÇIK     │
# │ LWM Re-entry Eşiği          │ %1.0     │ %0.7     │
# │ LWM Min Düşüş               │ %3.0     │ %0.5     │
# │ LWM Max Upside              │ %5.0     │ %3.0     │
# │ LWM Score Min               │ 50       │ 20       │
# │ LWM Max Reentry             │ 10       │ 15       │
# │ LWM Filtreler               │ -        │ KAPALI   │
# └─────────────────────────────┴──────────┴──────────┘
#
# ═══════════════════════════════════════════════════════════════════════════════
# 🔧 v74 GÜNCELLEME: Backtest v36 Optimal Parametreleri Uygulandı
# ═══════════════════════════════════════════════════════════════════════════════
# SORUN: Her Streamlit rerun'da global değişkenler sıfırlanıyordu
#        Bu yüzden tracking verileri kayboluyordu (farklı mgr_id'ler)
# ÇÖZÜM: LWM tracking verileri SQLite veritabanında tutuluyor (lwm_tracking tablosu)
#        Artık tüm thread'ler ve rerun'lar aynı veriyi görüyor
#
# ═══════════════════════════════════════════════════════════════════════════════
# 🔮 SHADOW TRADING SİSTEMİ (v45)
# ═══════════════════════════════════════════════════════════════════════════════
#
# AMAÇ:
# ─────
# Leading göstergeler (DIV_BLOCK, VOL_BLOCK, STM_BLOCK, CANDLE_BLOCK) ENTER'ı
# engellediğinde, "eğer girseydik ne olurdu?" sorusunu cevaplamak için hayali
# (shadow) trade kaydı tutuyoruz. GERÇEK İŞLEM YAPILMAZ, sadece log tutulur.
#
# NASIL ÇALIŞIR:
# ──────────────
# 1. Herhangi bir BLOCK tetiklendiğinde:
#    - Shadow trade kaydı oluşturulur (symbol, price, sl, tp, block_type)
#    - SQLite veritabanına yazılır: shadow_trades tablosu
#
# 2. Sonraki bar'larda (veya günlük batch):
#    - Açık shadow trade'ler kontrol edilir
#    - Fiyat SL'e ulaştı → LOSER (Block DOĞRU karar vermiş!)
#    - Fiyat TP'ye ulaştı → WINNER (Block YANLIŞ karar vermiş, fırsat kaçtı)
#    - 48 saat geçti → TIMEOUT
#
# ANALİZ:
# ───────
# Shadow Trading raporu şunu gösterir:
#
#   Block Tipi      | Sayı | WINNER | LOSER | Doğruluk
#   ----------------|------|--------|-------|----------
#   DIV_BLOCK       |  12  |   3    |   9   |   75%
#   VOL_BLOCK       |   8  |   2    |   6   |   75%
#   STM_BLOCK       |  18  |   7    |  11   |   61%
#   CANDLE_BLOCK    |   5  |   1    |   4   |   80%
#
# YORUMLAMA:
# ──────────
# - Doğruluk > %65 → Block iyi çalışıyor, parametreler uygun
# - Doğruluk < %50 → Block çok fazla fırsat kaçırıyor, gevşetilmeli
# - WINNER çok fazla → Eşiği düşür (daha az block)
# - LOSER çok fazla → Eşiği artır (daha çok block)
#
# PARAMETRE OPTİMİZASYONU:
# ────────────────────────
# 1. 7-14 gün shadow data topla
# 2. Her block tipi için doğruluk oranını hesapla
# 3. Doğruluk < %60 olan block'ların eşiklerini ayarla:
#
#    STM_BLOCK %55 doğruluk (çok fırsat kaçırıyor):
#    → stm_threshold: -2.0% → -2.5% veya -3.0%
#
#    DIV_BLOCK %80 doğruluk (çok iyi):
#    → Parametreler uygun, dokunma
#
# VERİTABANI ŞEMASI:
# ──────────────────
# CREATE TABLE shadow_trades (
#     id INTEGER PRIMARY KEY,
#     timestamp TEXT,           -- Oluşturma zamanı
#     symbol TEXT,              -- BTCUSDT, ETHUSDT, vs
#     block_type TEXT,          -- DIV_BLOCK, VOL_BLOCK, STM_BLOCK, CANDLE_BLOCK
#     entry_price REAL,         -- Block anındaki fiyat
#     sl_price REAL,            -- Stop Loss fiyatı
#     tp_price REAL,            -- Take Profit fiyatı
#     score INTEGER,            -- O anki skor
#     block_reason TEXT,        -- Tam block nedeni
#     status TEXT,              -- OPEN, WINNER, LOSER, TIMEOUT
#     close_price REAL,         -- Kapanış fiyatı (SL/TP/Timeout)
#     close_timestamp TEXT,     -- Kapanış zamanı
#     pnl_pct REAL              -- Hayali PnL yüzdesi
# );
#
# KULLANIM:
# ─────────
# 1. Shadow Trading otomatik çalışır (block olunca kayıt yapar)
# 2. Analiz için: Sol panel → "🔮 Shadow Trading Analizi" butonu
# 3. Veya manuel: SELECT * FROM shadow_trades WHERE status='OPEN'
#
# ÖNEMLİ:
# ───────
# - Shadow trade = GERÇEK PARA YOK, sadece simülasyon
# - Performans etkisi: ~1ms (ihmal edilebilir)
# - Disk kullanımı: ~1KB/trade (çok düşük)
#
# ═══════════════════════════════════════════════════════════════════════════════
#
# v10.53.45 ÖZELLİKLER:
#   - RSI Divergence: Bearish/Bullish divergence tespiti (1h TF)
#   - Volume Spike: Satış/Alış baskısı tespiti (15m TF)
#   - Short-Term Momentum: Son 5 bar'da fiyat değişimi (15m TF)
#   - Candle Patterns: Shooting Star, Engulfing, Hammer, Doji (1h TF)
#   - Shadow Trading: Block kararlarını değerlendirme sistemi
#   - UI: Her gösterge için açma/kapama ve parametre ayarları
#   - Watchlist tablosunda "Div", "Vol", "STM", "🕯️" sütunları
#   - ENTER koşullarına DIV_BLOCK, VOL_BLOCK, STM_BLOCK, CANDLE_BLOCK eklendi
#
# ═══════════════════════════════════════════════════════════════════════════════
# 📋 v40.2 TODO - VERİ TOPLANDIKTAN SONRA YAPILACAKLAR:
# ═══════════════════════════════════════════════════════════════════════════════
#
#   1. SCORE vs PNL KORELASYON ANALİZİ:
#      ─────────────────────────────────
#      SELECT 
#          CASE 
#              WHEN entry_score < 70 THEN '65-69'
#              WHEN entry_score < 75 THEN '70-74'
#              WHEN entry_score < 80 THEN '75-79'
#              WHEN entry_score < 85 THEN '80-84'
#              WHEN entry_score < 90 THEN '85-89'
#              ELSE '90+'
#          END as score_band,
#          COUNT(*) as trades,
#          AVG(pnl_pct) as avg_pnl,
#          SUM(CASE WHEN pnl_pct > 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as win_rate
#      FROM trade_analytics WHERE status = 'CLOSED'
#      GROUP BY score_band ORDER BY score_band
#
#   2. SORUN: "YÜKSEK SCORE = DAHA İYİ" YANILGISI
#      ─────────────────────────────────────────────
#      - Score 91 → Trend ZATEN olgun, geri çekilme riski yüksek
#      - Score 65 → Trend yeni başlıyor, potansiyel daha yüksek
#      - Tüm indikatörler aynı anda uyumluysa → GEÇ KALMIŞ olabilirsin!
#
#   3. ÇÖZÜM SEÇENEKLERİ (veri toplandıktan sonra karar ver):
#      ─────────────────────────────────────────────────────────
#      A) Dinamik SL/TP:
#         - Score 65-74 → SL %2.5, TP %8 (erken giriş, geniş hedef)
#         - Score 75-84 → SL %2.0, TP %6 (normal)
#         - Score 85+   → SL %1.5, TP %3 (geç giriş, dar hedef)
#
#      B) Max Score Filtresi:
#         - Score > 88 ise trade AÇMA (çok geç)
#
#      C) RSI Overbought Kontrolü:
#         - Score >= 85 AND RSI_1h >= 70 ise trade AÇMA
#
#   4. VERİ TOPLAMA SÜRESİ:
#      ─────────────────────
#      - Minimum: 1 hafta (~50-100 trade)
#      - Önerilen: 2 hafta (~100-200 trade)
#      - İdeal: 1 ay (~200-400 trade)
#
# ═══════════════════════════════════════════════════════════════════════════════
#
# ✅ v40.4 BUG FIX:
#   - SL/TP Takibi kapalıyken pozisyon kaydedilmeme bug'ı düzeltildi
#   - SORUN: enable_sl_tp=False olduğunda tüm pozisyon kaydetme bloğu atlanıyordu
#   - Sonuç: Aynı sembolden birden fazla alım yapılıyordu (duplicate trades)
#   - ÇÖZÜM: else bloğu eklenerek SL/TP kapalı olsa bile pozisyon kaydedilir
#
# ✅ v40.3 BUG FIX:
#   - LWM skip_waiting bug düzeltildi
#   - SORUN: LWM_REENTRY source'undan gelen pozisyonlar için skip_waiting=True
#            ayarlanıyordu, bu da Min Düşüş kontrolünün atlanmasına yol açıyordu
#   - Fiyat SL'den sadece %1 yukarıda bile olsa re-entry yapılıyordu!
#   - ÇÖZÜM: Her zaman skip_waiting=False (source ne olursa olsun düşüş bekle)
#   - 2 noktada düzeltildi: Trail-SL sonrası ve SELL sonrası
#
# ✅ v40.2 YENİ:
#   - trade_analytics tablosuna 7 yeni kolon eklendi:
#     • entry_macd_hist (MACD histogram 1h)
#     • entry_macd_rising (MACD yükseliyor mu? 0/1)
#     • entry_volume_ratio (Volume boost 0-1)
#     • entry_bb_position (Bollinger pozisyonu 0-1)
#     • entry_ema_aligned (EMA'lar hizalı mı? 0/1)
#     • entry_trend_score (TREND alt skoru 0-1)
#     • entry_reg_score (REG alt skoru 0-1)
#   - Score return'a "analytics" bölümü eklendi
#   - Normal Entry ve LWM Entry noktaları güncellendi
#   - Migration: Mevcut DB'ler için ALTER TABLE komutları
#
# ✅ v40.1 YENİ:
#   - RSI kayıt bug'ı düzeltildi (yanlış nested key)
#   - ADX kaydı eklendi (15m, 1h, 4h)
#
# ✅ v38 YENİ:
#   - SELL sonrası LWM takibinde Score Engine modu kontrolü eklendi
#   - Eski kod sadece pup_values okuyordu (Score Engine'de güncellenmez!)
#   - Yeni kod ai_mode kontrolü yaparak score_values veya pup_values kullanıyor
#   - Bu fix ile SELL sonrası LWM takibi Score Engine modunda doğru başlayacak
#   - RSI slider aralıkları 30-90 olarak genişletildi (tüm ENTER/EXIT RSI parametreleri)
#   - Normal BUY ile pozisyon açıldığında LWM takibi artık düzgün şekilde durduruluyor
#   - Önceden LWM takibi bellekte kalıyordu, şimdi "normal_buy" reason ile stop ediliyor
#   - LWM Re-entry'de Global Filtreler genişletildi: Düşük ADX ve MACD Rising eklendi
#   - Artık 4 filtre destekleniyor: Regime, SMC, Düşük ADX, MACD Rising
#
# ✅ v36 ÖZELLİKLERİ (baz alınan):
#   - MACD Rising Filtresi eklendi (UI checkbox)
#   - Koşul: MACD Histogram > 0 VE önceki bardan yükseliyor
#   - Backtest: AVAX +8% WR, MEME +4% WR iyileşmesi
#   - raw_data'ya macd_hist ve macd_hist_prev eklendi
#
# ✅ v35 ÖZELLİKLERİ (baz alınan):
#   - Low ADX Block 1h ADX kullanıyor (Watchlist ile tutarlı)
#
# ✅ v29 YENİ:
#   - ENTER Koşullarına RSI 15m Min eklendi (varsayılan: 40/75)
#   - EXIT Koşullarına RSI 15m Max eklendi (varsayılan: 40/75)
#   - UI'de yeni slider'lar: RSI 15m Min (ENTER), RSI 15m Max (EXIT)
#   - ENTER: Skor≥X + RSI_15m≥Y + RSI_1h≥Z + RSI_4h≥W
#   - EXIT: Skor≤X + RSI_15m<Y + RSI_1h<Z
#
# ✅ v27 İYİLEŞTİRME:
#   - Momentum Filter artık UI'den kapatılabilir
#   - Score Engine ayarlarında "Momentum Filter Aktif" checkbox'ı eklendi
#   - Backtest sonuçlarına göre: Filter OFF = +16% iyileşme (AVAX 180 gün)
#
# ✅ v25 ÖZELLİĞİ (opsiyonel):
#   - Momentum Filter: RSI 1h VE 4h her ikisi de düşüyorsa ENTER engellenir

# Kurulum (Eksiksiz):
#   pip install streamlit requests plotly pandas numpy scikit-learn streamlit-autorefresh ta xgboost websocket-client uuid
#   streamlit run BU_DOSYANIN_ADI.py

import os, csv, sys, time, json, hmac, hashlib, logging, random, re  # v16: re eklendi
from decimal import Decimal, getcontext,InvalidOperation
from typing import Optional, Tuple, List, Dict, Any
from urllib.parse import urlencode
import uuid

import sqlite3
import threading
import websocket
from copy import deepcopy
from contextlib import contextmanager
from collections import deque
from queue import Queue, Full as QueueFull  # ✅ ASYNC QUEUE için eklendi
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import sys
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta  # ✅ v25.1 FIX: Analytics için datetime eklendi
# --- Dosyanın üst kısmındaki importlara ekleyin ---
from concurrent.futures import ThreadPoolExecutor, as_completed # <- YENİ EKLENDİ
try:
    from xgboost import XGBClassifier
except ImportError:
    XGBClassifier = None
try:
    import ta
except ImportError:
    ta = None

# ============================================================================
# ✅ v10.52: LWM RE-ENTRY MANAGER (EMBEDDED)
# ============================================================================
# SL sonrası AI hala yükseliş sinyali veriyorsa, dip fiyattan tekrar giriş
# Artık ayrı dosya gerekmez - doğrudan ATLAS'a dahil

from enum import Enum
from dataclasses import dataclass, field

def _lwm_log(msg: str):
    """LWM loglama - _append_log_txt varsa kullan, yoksa print"""
    try:
        _append_log_txt(msg)
    except NameError:
        print(f"[LWM] {msg}")

class LWMTrackingStatus(Enum):
    """LWM Takip durumları"""
    WAITING_DROP = "waiting_drop"      # SL'den %X düşüş bekleniyor
    TRACKING_LWM = "tracking_lwm"      # LWM takip ediliyor
    READY_REENTRY = "ready_reentry"    # Re-entry için hazır
    STOPPED = "stopped"                # Takip durduruldu

@dataclass
class LWMTrackingData:
    """Bir sembol için LWM takip verisi"""
    symbol: str
    sl_exit_price: Decimal
    sl_exit_time: float
    entry_price: Decimal
    initial_pup: float
    last_pup: float = 0.0
    lwm: Decimal = Decimal("0")
    lwm_time: float = 0.0
    reentry_count: int = 0
    reentry_price: Decimal = Decimal("0")
    status: LWMTrackingStatus = LWMTrackingStatus.WAITING_DROP
    price_update_count: int = 0
    created_at: float = field(default_factory=time.time)
    last_update: float = field(default_factory=time.time)

class LWMReentryManager:
    """
    Low Water Mark Re-entry Manager
    SL sonrası AI hala yükseliş sinyali veriyorsa,
    dip fiyattan %X yükseldiğinde tekrar giriş sinyali verir.
    
    ✅ v70 FIX: SQLite persistence kullanır (thread-safe, Streamlit-safe)
    """
    
    def __init__(self, config: dict = None):
        # ✅ v70 FIX: Global config kullan, tracking SQLite'dan oku
        global _GLOBAL_LWM_CONFIG, _GLOBAL_LWM_LOCK
        
        self.config = _GLOBAL_LWM_CONFIG
        if config:
            _GLOBAL_LWM_CONFIG.update(config)
        
        self._lock = _GLOBAL_LWM_LOCK
        self._stats = {
            "total_trackings": 0,
            "successful_reentries": 0,
            "stopped_by_ai": 0,
            "stopped_by_timeout": 0,
            "stopped_by_limit": 0,
            "stopped_by_upside": 0,
        }
    
    @property
    def _tracking(self) -> dict:
        """✅ v70: Tracking'i her zaman DB'den oku"""
        return _lwm_db_get_all()
    
    def is_enabled(self) -> bool:
        # ✅ v53.52 FIX: Hem config hem global_settings kontrol et
        config_enabled = self.config.get("enabled", False) or self.config.get("sell_enabled", False)
        
        # Global settings'ten de kontrol et (thread-safe)
        global_enabled = False
        try:
            with _global_settings_lock:
                settings = _GLOBAL_DATA_STORE.get("settings", {})
                global_enabled = settings.get("lwm_enabled", False) or settings.get("lwm_sell_enabled", False)
        except:
            pass
        
        return config_enabled or global_enabled
    
    def start_tracking(self, symbol: str, sl_exit_price, current_pup: float, entry_price, skip_waiting_drop: bool = False, source: str = "unknown") -> tuple:
        """
        LWM takibini başlat.
        
        ✅ v70: SQLite persistence kullanır
        ✅ v76.1 FIX: stopped statüsündeki eski kayıtlar artık yeni takibi engellemez
        
        Args:
            skip_waiting_drop: True ise waiting_drop'u atla, direkt tracking_lwm'e başla
            source: Takip kaynağı (AI, SIGNAL_EXIT vb.)
        
        Returns: (success: bool, reason: str)
        """
        if not self.is_enabled():
            return False, "disabled"
        
        with self._lock:
            # ✅ v70: DB'den mevcut tracking'i kontrol et
            existing = _lwm_db_get(symbol)
            
            if existing:
                # ✅ v76.1 FIX: Eğer status='stopped' ise, eski kayıt geçersiz
                # Yeni SL için yeni takip başlatılabilmeli
                if existing.get('status') == 'stopped':
                    _lwm_db_delete(symbol)
                    _lwm_log(f"🗑️ LWM: {symbol} eski 'stopped' kaydı silindi, yeni takip başlatılacak")
                    existing = None  # Yeni kayıt oluşturulsun
                elif skip_waiting_drop:
                    # LWM re-entry'den gelen pozisyon tekrar SL/SELL olmuş
                    existing['sl_exit_price'] = float(sl_exit_price)
                    existing['sl_exit_time'] = time.time()
                    existing['lwm'] = float(sl_exit_price)
                    existing['lwm_time'] = time.time()
                    existing['status'] = 'tracking_lwm'
                    existing['last_pup'] = current_pup
                    existing['source'] = source
                    _lwm_db_save(symbol, existing)
                    _lwm_log(f"🔄 LWM Takip GÜNCELLENDI: {symbol} SL={sl_exit_price} → TRACKING_LWM (hızlı)")
                    return True, "updated"
                else:
                    return False, "already_tracking"
            
            # Max tracking kontrolü
            all_tracking = _lwm_db_get_all()
            if len(all_tracking) >= self.config["max_tracking_symbols"]:
                return False, f"max_symbols ({len(all_tracking)}/{self.config['max_tracking_symbols']})"
            
            # PUP eşik kontrolü
            ai_start_thr = self.config["ai_start_threshold"]
            if ai_start_thr > 0 and current_pup < ai_start_thr:
                return False, f"low_pup ({current_pup:.3f} < {ai_start_thr})"
            
            # ✅ v70: Yeni tracking verisini DB'ye kaydet
            initial_status = 'tracking_lwm' if skip_waiting_drop else 'waiting_drop'
            
            tracking_data = {
                'symbol': symbol,
                'sl_exit_price': float(sl_exit_price),
                'sl_exit_time': time.time(),
                'entry_price': float(entry_price),
                'initial_pup': current_pup,
                'last_pup': current_pup,
                'lwm': float(sl_exit_price),
                'lwm_time': time.time(),
                'reentry_count': 0,
                'reentry_price': 0,
                'status': initial_status,
                'source': source,
                'price_update_count': 0,
                'created_at': time.time(),
            }
            
            _lwm_db_save(symbol, tracking_data)
            
            self._stats["total_trackings"] += 1
            mode_str = "TRACKING_LWM (hızlı)" if skip_waiting_drop else "WAITING_DROP"
            _lwm_log(f"🔍 LWM Takip BAŞLADI: {symbol} SL={sl_exit_price} P_UP={current_pup:.3f} Mod={mode_str}")
            
            # v70: Debug log kaldırıldı (production)
            return True, "ok"
            return True, "ok"
    
    def update(self, symbol: str, current_price, current_pup: float):
        """✅ v70: SQLite persistence ile güncelle"""
        if not self.is_enabled():
            return None
        
        with self._lock:
            data = _lwm_db_get(symbol)
            if not data:
                return None
            
            current_price_float = float(current_price)
            now = time.time()
            
            data['price_update_count'] = data.get('price_update_count', 0) + 1
            data['last_pup'] = current_pup
            data['last_update'] = now
            
            # AI düşüş kontrolü (0 = devre dışı)
            ai_min_thr = self.config["ai_min_threshold"]
            if ai_min_thr > 0 and current_pup < ai_min_thr:
                self._stop_tracking(symbol, "ai_drop")
                return "STOPPED"
            
            # Re-entry limiti
            if data.get('reentry_count', 0) >= self.config["max_reentry_count"]:
                self._stop_tracking(symbol, "limit")
                return "STOPPED"
            
            # Durum bazlı işlem
            status = data.get('status', 'waiting_drop')
            if status == 'waiting_drop':
                result = self._handle_waiting_drop_v70(symbol, data, current_price_float)
            elif status == 'tracking_lwm':
                result = self._handle_tracking_lwm_v70(symbol, data, current_price_float)
            elif status == 'ready_reentry':
                result = "REENTRY"
            else:
                result = None
            
            # ✅ v82 FIX: Değişiklikleri kaydet (SADECE durdurulmadıysa)
            # BUG FIX: _stop_tracking() DELETE yaptıktan sonra burada SAVE yapılıyordu
            # Bu sonsuz döngüye neden oluyordu: DELETE → SAVE → DELETE → SAVE...
            if result != "STOPPED":
                _lwm_db_save(symbol, data)
            return result
    
    def _handle_waiting_drop_v70(self, symbol: str, data: dict, current_price: float):
        """✅ v70: SQLite dict ile çalışır"""
        sl_price = data['sl_exit_price']
        min_drop_pct = self.config["min_drop_from_sl_pct"]
        target_price = sl_price * (1 - min_drop_pct / 100)
        
        # Fiyat yukarı çıktı mı? (Tren kaçtı kontrolü)
        max_upside_pct = self.config["max_upside_abandon_pct"]
        abandon_price = sl_price * (1 + max_upside_pct / 100)
        
        if current_price >= abandon_price:
            _lwm_log(f"🚂 LWM TREN KAÇTI: {symbol} SL={sl_price:.6f} → Şimdi={current_price:.6f} (+{max_upside_pct}%), AI'a devrediliyor")
            self._stop_tracking(symbol, "upside")
            return "STOPPED"
        
        # LWM güncelle (dip takibi)
        if current_price < data.get('lwm', sl_price):
            data['lwm'] = current_price
            data['lwm_time'] = time.time()
        
        # Yeterince düştü mü?
        if current_price <= target_price:
            data['status'] = 'tracking_lwm'
            _lwm_log(f"📉 LWM Düşüş OK: {symbol} SL={sl_price} → Şimdi={current_price} (-{min_drop_pct}%)")
        
        return None
    
    def _handle_tracking_lwm_v70(self, symbol: str, data: dict, current_price: float):
        """✅ v70: SQLite dict ile çalışır
        ✅ v90: Sinyal SELL olmamalı kontrolü eklendi
        """
        sl_price = data['sl_exit_price']
        max_upside_pct = self.config["max_upside_abandon_pct"]
        abandon_price = sl_price * (1 + max_upside_pct / 100)
        
        if current_price >= abandon_price:
            _lwm_log(f"🚂 LWM TREN KAÇTI (tracking): {symbol} SL={sl_price:.6f} → Şimdi={current_price:.6f} (+{max_upside_pct}%), AI'a devrediliyor")
            self._stop_tracking(symbol, "upside")
            return "STOPPED"
        
        # Dip takibi
        lwm = data.get('lwm', sl_price)
        if current_price < lwm:
            data['lwm'] = current_price
            data['lwm_time'] = time.time()
            return None
        
        # Re-entry kontrolü
        reentry_thr_pct = self.config["reentry_threshold_pct"]
        reentry_target = lwm * (1 + reentry_thr_pct / 100)
        
        if current_price >= reentry_target:
            # ✅ v90 YENİ: Sinyal SELL olmamalı (skor >= 0.5 = BUY/HOLD sinyali)
            current_pup = data.get('last_pup', 0.5)
            signal_not_sell = current_pup >= 0.5
            
            if signal_not_sell:
                data['status'] = 'ready_reentry'
                data['reentry_price'] = current_price
                _lwm_log(f"🚀 LWM RE-ENTRY SİNYALİ: {symbol} LWM={lwm} → Şimdi={current_price} (Skor={current_pup:.2f})")
                return "REENTRY"
            else:
                # Sinyal SELL - bekle, sonraki bar'da tekrar dene
                _lwm_log(f"⏳ LWM RE-ENTRY BEKLİYOR: {symbol} Sinyal SELL (Skor={current_pup:.2f} < 0.50), BUY/HOLD bekleniyor")
                return None
        
        return None
    
    def should_reentry(self, symbol: str) -> bool:
        """
        Re-entry yapılmalı mı kontrol et.
        ✅ v70: SQLite persistence
        """
        if not self.is_enabled():
            return False
        with self._lock:
            data = _lwm_db_get(symbol)
            if not data:
                return False
            if data.get('price_update_count', 0) < self.config["min_price_updates"]:
                return False
            if data.get('status') == 'ready_reentry':
                # Atomik olarak durumu değiştir
                data['status'] = 'stopped'
                _lwm_db_save(symbol, data)
                return True
            return False
    
    def get_reentry_price(self, symbol: str):
        """✅ v70: SQLite'dan oku"""
        with self._lock:
            data = _lwm_db_get(symbol)
            if not data:
                return None
            return data.get('reentry_price')
    
    def get_tracking_data(self, symbol: str):
        """✅ v70: SQLite'dan oku"""
        with self._lock:
            return _lwm_db_get(symbol)
    
    def stop_tracking(self, symbol: str, reason: str = "manual") -> bool:
        with self._lock:
            return self._stop_tracking(symbol, reason)
    
    def _stop_tracking(self, symbol: str, reason: str) -> bool:
        """✅ v70: SQLite'dan sil"""
        existing = _lwm_db_get(symbol)
        if not existing:
            return False
        
        _lwm_db_delete(symbol)
        
        if reason == "ai_drop":
            self._stats["stopped_by_ai"] += 1
        elif reason == "timeout":
            self._stats["stopped_by_timeout"] += 1
        elif reason in ("limit", "limit_after_reentry"):
            self._stats["stopped_by_limit"] += 1
        elif reason == "upside":
            self._stats["stopped_by_upside"] += 1
        
        _lwm_log(f"🛑 LWM Takip DURDU: {symbol} (sebep: {reason})")
        
        # v70: Debug log kaldırıldı (production)
        return True
    
    def mark_reentry_done(self, symbol: str) -> bool:
        """
        Re-entry başarılı olduğunda çağrılır.
        ✅ v70: SQLite güncelle
        """
        with self._lock:
            existing = _lwm_db_get(symbol)
            if not existing:
                return False
            
            existing['reentry_count'] = existing.get('reentry_count', 0) + 1
            self._stats["successful_reentries"] += 1
            
            if existing['reentry_count'] >= self.config["max_reentry_count"]:
                self._stop_tracking(symbol, "limit_after_reentry")
            else:
                existing['status'] = 'waiting_drop'
                existing['lwm'] = existing.get('reentry_price', 0)
                _lwm_db_save(symbol, existing)
                _lwm_log(f"⏸️ LWM Takip PAUSE: {symbol} (pozisyon açık, re-entry #{existing['reentry_count']})")
            return True
    
    def get_all_tracking(self) -> dict:
        """✅ v70: SQLite'dan oku
        ✅ v76.1 FIX: Stopped olanları filtrele - sadece aktif takipleri döndür
        """
        with self._lock:
            all_data = _lwm_db_get_all()
            # ✅ v76.1 FIX: Stopped olanlar aktif takip değil, listeye dahil etme
            return {k: v for k, v in all_data.items() if v.get('status') != 'stopped'}
    
    def get_stats(self) -> dict:
        with self._lock:
            db_tracking = _lwm_db_get_all()
            return {
                **self._stats,
                "active_trackings": len(db_tracking),
                "tracking_symbols": list(db_tracking.keys()),
            }

# ============================================================================
# ✅ v70 FIX: GLOBAL LWM TRACKING (Thread-Safe, Streamlit-Safe)
# ============================================================================
# SORUN: Her Streamlit rerun'da _LWM_MANAGER_INSTANCE sıfırlanıyordu
# ÇÖZÜM: LWM tracking'i SQLite veritabanında tut - kalıcı ve thread-safe

# Global LWM Config (her çağrıda settings'ten güncellenir)
_GLOBAL_LWM_CONFIG = {
    "enabled": True,                    # ✅ OPTİMİZE: AÇIK
    "sell_enabled": True,               # ✅ OPTİMİZE: AÇIK (SELL sonrası re-entry)
    "reentry_threshold_pct": 0.7,       # ✅ OPTİMİZE: %0.7
    "min_drop_from_sl_pct": 0.5,        # ✅ OPTİMİZE: %0.5
    "ai_min_threshold": 0.20,           # ✅ OPTİMİZE: 20 (lwm_score_min)
    "ai_start_threshold": 0.20,         # ✅ OPTİMİZE: 20
    "max_reentry_count": 15,            # ✅ OPTİMİZE: 15
    "max_upside_abandon_pct": 3.0,      # ✅ OPTİMİZE: %3.0
    "tracking_timeout_hours": 24,
    "max_tracking_symbols": 10,
    "min_price_updates": 5,
}
_GLOBAL_LWM_LOCK = threading.RLock()

# ═══════════════════════════════════════════════════════════════════════════════
# ✅ v70: LWM SQLite Persistence Fonksiyonları
# ═══════════════════════════════════════════════════════════════════════════════

def _init_lwm_table():
    """✅ v84: RAM tabanlı LWM - SQLite tablosu artık gerekli değil"""
    pass  # RAM kullanıyoruz, tablo oluşturmaya gerek yok

# ═══════════════════════════════════════════════════════════════════
# ✅ v88.1: STREAMLIT CACHE TABANLI LWM STORAGE
# Sorun: Ana dosyadaki global değişkenler her Streamlit rerun'da sıfırlanıyor
# Çözüm: @st.cache_resource ile Streamlit'in kendi cache mekanizmasını kullan
# Avantajlar:
#   - Dosya I/O yok (JSON/SQLite gereksiz)
#   - 0 gecikme (anında erişim)
#   - Streamlit rerun'dan ETKİLENMEZ
#   - Thread-safe (lock ile)
#   - Server restart'a kadar kalıcı
# ═══════════════════════════════════════════════════════════════════

@st.cache_resource
def _get_lwm_storage():
    """Streamlit cache'de tutulan LWM storage - rerun'dan etkilenmez"""
    return {
        "tracking": {},
        "lock": threading.RLock(),
        "initialized": True
    }

def _lwm_db_save(symbol: str, data: dict):
    """LWM tracking verisini Streamlit cache'e kaydet"""
    storage = _get_lwm_storage()
    with storage["lock"]:
        storage["tracking"][symbol] = data.copy()

def _lwm_db_delete(symbol: str):
    """LWM tracking verisini Streamlit cache'den sil"""
    storage = _get_lwm_storage()
    with storage["lock"]:
        if symbol in storage["tracking"]:
            del storage["tracking"][symbol]
            _lwm_log(f"🗑️ LWM DELETE: {symbol}")

def _lwm_db_get_all() -> dict:
    """Tüm LWM tracking verilerini Streamlit cache'den oku"""
    storage = _get_lwm_storage()
    with storage["lock"]:
        return storage["tracking"].copy()

def _lwm_db_get(symbol: str) -> dict:
    """Belirli bir sembol için LWM tracking verisini Streamlit cache'den oku"""
    storage = _get_lwm_storage()
    with storage["lock"]:
        data = storage["tracking"].get(symbol)
        return data.copy() if data else None

# Geriye uyumluluk için eski değişkenler (kullanılmıyor ama import hataları önlenir)
_LWM_RAM_TRACKING = {}  # Kullanılmıyor - _get_lwm_storage() kullanılıyor
_LWM_RAM_LOCK = threading.RLock()  # Kullanılmıyor

# Başlangıçta tablo oluştur
try:
    _init_lwm_table()
except:
    pass

# ✅ v88.1: Manager instance'ı da cache_resource ile koru
@st.cache_resource
def _get_cached_lwm_manager():
    """Streamlit cache'de tutulan LWM Manager instance"""
    mgr = LWMReentryManager()
    
    # Config.json'dan değerleri yükle
    try:
        from pathlib import Path
        import json
        config_path = Path("atlas_config.json")
        if config_path.exists():
            with open(config_path, "r") as f:
                saved_config = json.load(f)
            _GLOBAL_LWM_CONFIG["enabled"] = saved_config.get("lwm_enabled", True)
            _GLOBAL_LWM_CONFIG["sell_enabled"] = saved_config.get("lwm_sell_enabled", True)
            _GLOBAL_LWM_CONFIG["reentry_threshold_pct"] = saved_config.get("lwm_reentry_thr", 0.7)
            _GLOBAL_LWM_CONFIG["min_drop_from_sl_pct"] = saved_config.get("lwm_min_drop", 0.5)
            _GLOBAL_LWM_CONFIG["ai_min_threshold"] = saved_config.get("lwm_ai_min", 0.20)
            _GLOBAL_LWM_CONFIG["ai_start_threshold"] = saved_config.get("lwm_ai_min", 0.20)
            _GLOBAL_LWM_CONFIG["max_reentry_count"] = saved_config.get("lwm_max_reentry", 15)
            _GLOBAL_LWM_CONFIG["max_upside_abandon_pct"] = saved_config.get("lwm_max_upside", 3.0)
    except Exception as e:
        pass
    
    # Init log - sadece bir kez yazılacak
    cache_tracking = _lwm_db_get_all()
    if cache_tracking:
        _lwm_log(f"✅ LWM Manager INIT | Cache'de {len(cache_tracking)} tracking | symbols={list(cache_tracking.keys())}")
    else:
        _lwm_log(f"✅ LWM Manager INIT | Cache boş | enabled={_GLOBAL_LWM_CONFIG['enabled']}")
    
    return mgr

# Geriye uyumluluk için eski değişkenler
_LWM_MANAGER_INSTANCE = None  # Kullanılmıyor - _get_cached_lwm_manager() kullanılıyor
_LWM_MANAGER_LOCK = threading.Lock()  # Kullanılmıyor

def get_lwm_manager() -> LWMReentryManager:
    """LWM Manager - Streamlit cache ile korunuyor."""
    mgr = _get_cached_lwm_manager()
    
    # Her çağrıda config'i settings'ten güncelle (UI değişiklikleri için)
    try:
        settings = _GLOBAL_DATA_STORE.get("settings", {})
        if settings:
            _GLOBAL_LWM_CONFIG["enabled"] = settings.get("lwm_enabled", _GLOBAL_LWM_CONFIG["enabled"])
            _GLOBAL_LWM_CONFIG["sell_enabled"] = settings.get("lwm_sell_enabled", _GLOBAL_LWM_CONFIG["sell_enabled"])
    except:
        pass
    
    return mgr

# LWM her zaman aktif (embedded)
HAS_LWM_REENTRY = True


# ============================================================================
# ✅ v10.33: CACHE FRESHNESS CHECK - Eski cache'leri otomatik temizle
# ============================================================================
# @st.cache_resource sonsuza kadar veri tutuyor - bu Feb 2025 sorununun kaynağı!
# Session başlangıcında eski cache'leri temizle

# ============================================================================
# ✅ v10.36: THREAD-SAFE GLOBAL CACHE (DÜZELTME)
# ============================================================================
# Thread'ler st.session_state'e erişemiyor, bu yüzden global dict kullanıyoruz
# Global dict'ler Streamlit rerun'larında KORUNUR (module cache)
# Sadece sayfa yenilemede (F5) veya server restart'ta sıfırlanır

_KLINE_CACHE = {"data": {}, "time": {}}
_KLINE_CACHE_LOCK = threading.Lock()

_AI_PREDICTION_CACHE = {"data": {}, "time": {}}
_AI_PREDICTION_CACHE_LOCK = threading.Lock()

_TOP_MOVERS_CACHE = {"data": {}, "time": {}}
_TOP_MOVERS_CACHE_LOCK = threading.Lock()

# ✅ v12.1: MTF (Multi-Timeframe) Trend Cache
_MTF_CACHE = {"data": {}, "time": {}}
_MTF_CACHE_LOCK = threading.Lock()
_MTF_CACHE_TTL = 300  # 5 dakika cache (üst zaman dilimi yavaş değişir)

# ✅ v51 HIZ OPT: SMC (Smart Money Concepts) Cache
_SMC_CACHE = {"data": {}, "time": {}}
_SMC_CACHE_LOCK = threading.Lock()
_SMC_CACHE_TTL = 30  # ✅ v51 FIX: Sentiment ile aynı (30sn)

# ✅ v51 HIZ OPT: Sentiment Cache
_SENTIMENT_CACHE = {"data": {}, "time": {}}
_SENTIMENT_CACHE_LOCK = threading.Lock()
_SENTIMENT_CACHE_TTL = 30  # ✅ v51 FIX: 60sn'den 30sn'ye düşürüldü

# ✅ v10.37: Aktif (TRADING) sembolleri cache'le - delist edilmiş sembolleri filtrele
_ACTIVE_SYMBOLS_CACHE = {"symbols": set(), "timestamp": 0}
_ACTIVE_SYMBOLS_CACHE_LOCK = threading.Lock()
_ACTIVE_SYMBOLS_TTL = 3600  # 1 saat - exchangeInfo sık değişmez

# ✅ v10.36: Session başlangıcını takip et
# st.session_state sayfa yenilemede sıfırlanır, bu sayede yeni session'ı tespit edebiliriz
def _ensure_cache_fresh():
    """
    Yeni browser session'da cache'leri temizle.
    Streamlit rerun'larında ÇALIŞMAZ (session_state korunur).
    Sayfa yenilemede (F5) ÇALIŞIR (session_state sıfırlanır).
    """
    try:
        # Session state'e erişilebiliyorsa kontrol et
        if "_atlas_session_id" not in st.session_state:
            # Yeni session! Cache'leri temizle
            st.session_state["_atlas_session_id"] = time.time()
            
            with _KLINE_CACHE_LOCK:
                _KLINE_CACHE["data"].clear()
                _KLINE_CACHE["time"].clear()
            
            with _AI_PREDICTION_CACHE_LOCK:
                _AI_PREDICTION_CACHE["data"].clear()
                _AI_PREDICTION_CACHE["time"].clear()
            
            with _TOP_MOVERS_CACHE_LOCK:
                _TOP_MOVERS_CACHE["data"].clear()
                _TOP_MOVERS_CACHE["time"].clear()
            
            print(f"🧹 ATLAS v36: Yeni session - cache'ler temizlendi")
        # else: Mevcut session, cache'ler korunuyor
    except Exception as e:
        # Thread içindeyiz veya başka hata
        print(f"⚠️ Cache kontrolü hatası: {e}")

# ---------------- Page / Globals ----------------
st.set_page_config(page_title="Atlas Enterprise AI Algo-Trading Suite", page_icon="🤖", layout="wide")

# Session kontrolü (sadece yeni session'da temizler)
_ensure_cache_fresh()

# ============================================================================
# 🔧 SİYAH EKRAN ÇÖZÜMÜ: Hemen bir şey göster!
# ============================================================================
# Streamlit'in bir şey render etmesi için en başta bir UI elementi lazım
_loading_placeholder = st.empty()
_loading_placeholder.info("⏳ ATLAS yükleniyor... Lütfen bekleyin.")

# Debug için progress bar
_progress_bar = st.progress(0, text="Modüller yükleniyor...")

# Autorefresh'i de hemen yükle (varsa)
try:
    from streamlit_autorefresh import st_autorefresh
    _AUTOREFRESH_AVAILABLE = True
    _progress_bar.progress(10, text="✅ Autorefresh yüklendi")
except ImportError:
    _AUTOREFRESH_AVAILABLE = False
    _progress_bar.progress(10, text="⚠️ Autorefresh yok (opsiyonel)")

# ============================================================================

# ============================================================================
# 🔧 API CONFIGURATION (Centralized)
# ============================================================================
API_CONFIG = {
    "binance_com": {
        "rest_url": "https://api.binance.com",
        "ws_url": "wss://stream.binance.com:9443"
    },
    "binance_tr": {
        "rest_url": "https://api.binance.tr",
        "ws_url": "wss://stream.trbinance.com:9443"
    },
    "timeouts": {
        "http_request": 10,  # seconds
        "ws_reconnect": 30   # seconds
    }
}

# ============================================================================
# ✅ v10.52: LWM RE-ENTRY KONFİGÜRASYON
# ============================================================================
# SL sonrası dip fiyattan tekrar giriş için ayarlar
# ✅ v75 OPTİMİZE: Backtest Aşama 21-38 sonuçlarıyla güncellendi
LWM_REENTRY_CONFIG = {
    "enabled": True,                     # ✅ OPTİMİZE: AÇIK
    "reentry_threshold_pct": 0.7,        # ✅ OPTİMİZE: %0.7
    "min_drop_from_sl_pct": 0.5,         # ✅ OPTİMİZE: %0.5
    "ai_min_threshold": 0.20,            # ✅ OPTİMİZE: 20 (lwm_score_min)
    "ai_start_threshold": 0.20,          # ✅ OPTİMİZE: 20
    "max_reentry_count": 15,             # ✅ OPTİMİZE: 15
    "tracking_timeout_hours": 24,        # 24 saat sonra takibi bırak
    "max_tracking_symbols": 10,          # Aynı anda maksimum takip edilecek sembol
}

def get_api_url(exchange: str, url_type: str = "rest") -> str:
    """Get API URL for given exchange"""
    if exchange == "Binance TR":
        config = API_CONFIG["binance_tr"]
    else:
        config = API_CONFIG["binance_com"]
    
    return config["rest_url"] if url_type == "rest" else config["ws_url"]

TR = ZoneInfo("Europe/Istanbul")
TZ_TR = TR  # ✅ v25.1 FIX: Analytics için alias
getcontext().prec = 28
D = Decimal

def safe_decimal_conversion(value, default=None):
    """Güvenli Decimal dönüşümü"""
    if default is None:
        default = D(0)
    if isinstance(value, Decimal):
        return value
    try:
        if isinstance(value, (int, float)):
            return D(str(value))
        elif isinstance(value, str):
            return D(value)
        else:
            return default
    except (InvalidOperation, ValueError, TypeError) as e:
        _append_log_txt(f"[WARN] Decimal Dönüşüm Hatası: {type(e).__name__} - {e}")
        return default
if 'dry_run' not in globals(): globals()['dry_run'] = True

# --- YENİ: v5.0 Global Veri Deposu (Thread-Safe) ---
_progress_bar.progress(20, text="Global veri deposu hazırlanıyor...")

# ✅ v10.16 FIX: @st.cache_resource ile Streamlit rerun'larında persist et
@st.cache_resource
def _get_global_data_store():
    return {
        "settings": {},
        "positions": {},
        "ws_data": {},
        "status": {
            "ws_connected": False,
            "last_scan_time": 0,
            "last_ai_train_time": {}  # ✅ FIX 6: AI retrain tracking {symbol: timestamp}
        }
    }

_GLOBAL_DATA_STORE = _get_global_data_store()
_global_settings_lock = threading.Lock()

# ═══════════════════════════════════════════════════════════════════════════════
# ✅ v8 YENİ: Coin Bazlı SL/TP Preset'leri (Walk-Forward Backtest Sonuçları)
# ═══════════════════════════════════════════════════════════════════════════════
COIN_SL_TP_PRESETS = {
    # Meme Coins - Yüksek Volatilite
    'BONKUSDT':  {'mode': 'ATR',   'sl': 3.0, 'tp': 6.0,  'exit': 55, 'desc': 'Meme (Yüksek Vol)'},
    'MEMEUSDT':  {'mode': 'FIXED', 'sl': 3.5, 'tp': 10.5, 'exit': 60, 'desc': 'Meme (Orta Vol)'},
    'WIFUSDT':   {'mode': 'ATR',   'sl': 3.0, 'tp': 9.0,  'exit': 65, 'desc': 'Meme (Orta Vol)'},  # v16: FIXED→ATR, exit 55→65
    'FLOKIUSDT': {'mode': 'ATR',   'sl': 3.5, 'tp': 7.0,  'exit': 60, 'desc': 'Meme (Orta Vol)'},
    'PEPEUSDT':  {'mode': 'FIXED', 'sl': 3.5, 'tp': 10.5, 'exit': 60, 'desc': 'Meme (Düşük Vol)'},
    # Layer-1 / Altcoin
    'SOLUSDT':   {'mode': 'ATR',   'sl': 2.5, 'tp': 5.0,  'exit': 60, 'desc': 'Layer-1'},
    'AVAXUSDT':  {'mode': 'ATR',   'sl': 3.5, 'tp': 7.0,  'exit': 60, 'desc': 'Layer-1'},
    'AXLUSDT':   {'mode': 'ATR',   'sl': 2.5, 'tp': 5.0,  'exit': 55, 'desc': 'Altcoin'},
    # Major Coins - Düşük Volatilite
    'ETHUSDT':   {'mode': 'FIXED', 'sl': 3.0, 'tp': 9.0,  'exit': 55, 'desc': 'Major'},
    'XRPUSDT':   {'mode': 'FIXED', 'sl': 4.0, 'tp': 12.0, 'exit': 60, 'desc': 'Major'},
    'BTCUSDT':   {'mode': 'FIXED', 'sl': 3.0, 'tp': 9.0,  'exit': 55, 'desc': 'Major'},
    # TRY Pariteler (USDT ile aynı mantık)
    'BONKTRY':   {'mode': 'ATR',   'sl': 3.0, 'tp': 6.0,  'exit': 55, 'desc': 'Meme (TRY)'},
    'ETHTRY':    {'mode': 'FIXED', 'sl': 3.0, 'tp': 9.0,  'exit': 55, 'desc': 'Major (TRY)'},
    'SOLTRY':    {'mode': 'ATR',   'sl': 2.5, 'tp': 5.0,  'exit': 60, 'desc': 'Layer-1 (TRY)'},
    'BTCTRY':    {'mode': 'FIXED', 'sl': 3.0, 'tp': 9.0,  'exit': 55, 'desc': 'Major (TRY)'},
    'XRPTRY':    {'mode': 'FIXED', 'sl': 4.0, 'tp': 12.0, 'exit': 60, 'desc': 'Major (TRY)'},
    'AVAXTRY':   {'mode': 'ATR',   'sl': 3.5, 'tp': 7.0,  'exit': 60, 'desc': 'Layer-1 (TRY)'},
}

def get_sltp_for_symbol(symbol: str, bot_settings: dict) -> dict:
    """
    Coin için SL/TP ayarlarını döndür.
    Öncelik: 1) Manuel Override 2) Akıllı Preset 3) Global Ayar
    v16: exit değeri de döndürülüyor
    """
    # 1. Manuel override kontrolü
    overrides = bot_settings.get("coin_sltp_overrides", {})
    if symbol in overrides:
        ov = overrides[symbol]
        return {
            'mode': ov.get('mode', 'FIXED'),
            'sl': ov.get('sl', 3.0),
            'tp': ov.get('tp', 9.0),
            'exit': ov.get('exit'),  # v16: EXIT eklendi (None olabilir)
            'source': 'manual_override'
        }
    
    # 2. Akıllı preset kontrolü
    smart_preset = bot_settings.get("smart_preset_enabled", False)
    if smart_preset and symbol in COIN_SL_TP_PRESETS:
        preset = COIN_SL_TP_PRESETS[symbol]
        return {
            'mode': preset['mode'],
            'sl': preset['sl'],
            'tp': preset['tp'],
            'exit': preset.get('exit'),  # v16: EXIT eklendi
            'source': 'preset'
        }
    
    # 3. Global ayar (fallback)
    atr_enabled = bot_settings.get("atr_sl_enabled", False)
    if atr_enabled:
        return {
            'mode': 'ATR',
            'sl': bot_settings.get("atr_sl_mult", 3.5),
            'tp': bot_settings.get("atr_tp_mult", 7.0),  # ✅ BACKTEST UYUMLU: 7.0
            'exit': None,  # v16: Global'de EXIT yok
            'source': 'global_atr'
        }
    else:
        return {
            'mode': 'FIXED',
            'sl': bot_settings.get("sl_pct", 0.03),
            'tp': bot_settings.get("tp_pct", 9.0),
            'exit': None,  # v16: Global'de EXIT yok
            'source': 'global_fixed'
        }
_global_positions_lock = threading.Lock()
_global_ws_data_lock = threading.Lock()
_global_training_data_lock = threading.Lock()  # AI eğitim verisi için yeni lock

# ✅ v10.10 FIX: Silinmiş pozisyonları takip et (race condition önleme)
# Pozisyon silindiğinde buraya eklenir, trailing monitor bu seti kontrol eder
# ✅ v10.14 FIX: @st.cache_resource ile Streamlit rerun'larında persist et
@st.cache_resource
def _get_deleted_positions_set():
    return set()

_DELETED_POSITIONS = _get_deleted_positions_set()
_deleted_positions_lock = threading.Lock()

# ✅ v10.15 FIX: AI retrain zamanlarını persist et (her refresh'te sıfırlanmasın)
@st.cache_resource
def _get_ai_train_times_dict():
    return {}

_AI_TRAIN_TIMES = _get_ai_train_times_dict()

# ... (Mevcut global değişkenler) ...
_global_status_lock = threading.Lock()
_db_lock = threading.Lock()

# ============================================================================
# ✅ v53.49: KAYIP BAZLI DİNAMİK COOLDOWN
# Kayıp büyüklüğüne göre sembol bazında ekstra cooldown uygular
# ============================================================================
@st.cache_resource
def _get_symbol_loss_cooldown_dict():
    return {}  # {symbol: {"until": timestamp, "loss_pct": float, "cooldown_sec": int}}

_SYMBOL_LOSS_COOLDOWN = _get_symbol_loss_cooldown_dict()
_symbol_loss_cooldown_lock = threading.Lock()

def _get_loss_cooldown_seconds(loss_pct: float) -> int:
    """Kayıp yüzdesine göre cooldown süresini hesapla"""
    loss = abs(loss_pct)
    
    # UI'den değerleri al
    small_threshold = st.session_state.get("loss_cd_small_threshold", 0.5)
    large_threshold = st.session_state.get("loss_cd_large_threshold", 1.0)
    small_cd = st.session_state.get("loss_cd_small_sec", 300)
    medium_cd = st.session_state.get("loss_cd_medium_sec", 600)
    large_cd = st.session_state.get("loss_cd_large_sec", 900)
    
    if loss > large_threshold:
        return large_cd
    elif loss > small_threshold:
        return medium_cd
    else:
        return small_cd

def _set_loss_cooldown(symbol: str, loss_pct: float):
    """Kayıp sonrası o sembol için cooldown set et"""
    if not st.session_state.get("loss_cooldown_enabled", True):
        return
    
    cooldown_sec = _get_loss_cooldown_seconds(loss_pct)
    until_time = time.time() + cooldown_sec
    
    with _symbol_loss_cooldown_lock:
        _SYMBOL_LOSS_COOLDOWN[symbol] = {
            "until": until_time,
            "loss_pct": loss_pct,
            "cooldown_sec": cooldown_sec
        }
    
    # Kayıp büyüklük kategorisi
    loss = abs(loss_pct)
    small_thr = st.session_state.get("loss_cd_small_threshold", 0.5)
    large_thr = st.session_state.get("loss_cd_large_threshold", 1.0)
    
    if loss > large_thr:
        size = "BÜYÜK"
    elif loss > small_thr:
        size = "ORTA"
    else:
        size = "KÜÇÜK"
    
    _append_log_txt(f"🛡️ LOSS_COOLDOWN: {symbol} {loss_pct:+.2f}% ({size}) → {cooldown_sec}s cooldown başladı")

def _check_loss_cooldown(symbol: str) -> tuple:
    """
    Sembol için aktif kayıp cooldown var mı kontrol et
    Returns: (is_blocked: bool, remaining_sec: int, info: dict)
    """
    if not st.session_state.get("loss_cooldown_enabled", True):
        return False, 0, {}
    
    with _symbol_loss_cooldown_lock:
        if symbol not in _SYMBOL_LOSS_COOLDOWN:
            return False, 0, {}
        
        info = _SYMBOL_LOSS_COOLDOWN[symbol]
        until_time = info.get("until", 0)
        current_time = time.time()
        
        if current_time < until_time:
            remaining = int(until_time - current_time)
            return True, remaining, info
        else:
            # Cooldown bitti, temizle
            del _SYMBOL_LOSS_COOLDOWN[symbol]
            return False, 0, {}

# ============================================================================
# 🔒 P0 FIX #1: SAFE LOCK ACQUISITION WITH TIMEOUT
# Prevents infinite wait and system hangs
# ============================================================================
# contextmanager already imported at top of file

@contextmanager
def safe_lock(lock, timeout=30, lock_name="unknown"):
    """
    Context manager for lock acquisition with timeout.
    Prevents infinite hangs if lock holder crashes.
    
    Usage:
        with safe_lock(_global_positions_lock, lock_name="positions"):
            # critical section
    """
    acquired = lock.acquire(timeout=timeout)
    if not acquired:
        error_msg = f"🔴 DEADLOCK WARNING: Failed to acquire {lock_name} lock after {timeout}s"
        _append_log_txt(error_msg)
        raise TimeoutError(error_msg)
    try:
        yield
    finally:
        lock.release()

# ============================================================================
# 🔧 FORMAL VERIFICATION FIX-A: ATOMIC STATE TRANSITIONS
# Thread-safe position state changes with validation
# ============================================================================

# Valid state transitions map
_VALID_STATE_TRANSITIONS = {
    None: ["OPEN"],  # New position
    "OPEN": ["UPDATING_SL", "UPDATING_TP", "CLOSING"],
    "UPDATING_SL": ["OPEN", "CLOSING"],
    "UPDATING_TP": ["OPEN", "CLOSING"],
    "CLOSING": ["CLOSED", "OPEN", "FAILED_CLOSE"],  # OPEN = retry
    "FAILED_CLOSE": ["CLOSING", "CLOSED"],  # Manual retry allowed
    "CLOSED": [],  # Terminal state
}

def atomic_state_transition(symbol: str, expected_from: str, to_state: str, 
                           extra_updates: dict = None, force: bool = False) -> bool:
    """
    Thread-safe atomic state transition with validation.
    
    Args:
        symbol: Position symbol
        expected_from: Expected current state (validates before change)
        to_state: Target state
        extra_updates: Additional fields to update (e.g., {"retry_count": 0})
        force: If True, skip state validation (emergency use only)
    
    Returns:
        True if transition successful, False otherwise
    """
    with _global_positions_lock:
        pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
        if not pos:
            _append_log_txt(f"⚠️ ATOMIC_TRANSITION: {symbol} not found in RAM")
            return False
        
        current_state = pos.get("status", "OPEN")
        
        # Validate transition (unless forced)
        if not force:
            if current_state != expected_from:
                _append_log_txt(f"⚠️ ATOMIC_TRANSITION: {symbol} state mismatch - expected {expected_from}, got {current_state}")
                return False
            
            valid_targets = _VALID_STATE_TRANSITIONS.get(current_state, [])
            if to_state not in valid_targets:
                _append_log_txt(f"⚠️ ATOMIC_TRANSITION: Invalid {current_state} → {to_state} for {symbol}")
                return False
        
        # Create updated copy (immutability)
        updated_pos = pos.copy()
        updated_pos["status"] = to_state
        updated_pos["status_timestamp"] = time.time()
        
        # Apply extra updates
        if extra_updates:
            updated_pos.update(extra_updates)
        
        # Atomic write
        _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
        
        _append_log_txt(f"✅ STATE: {symbol} {current_state} → {to_state}")
        return True

def get_position_copy(symbol: str) -> dict:
    """
    Get a COPY of position data (thread-safe read).
    
    IMPORTANT: Always use this instead of direct dict access!
    """
    with _global_positions_lock:
        pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
        return pos.copy() if pos else None

def update_position_fields(symbol: str, updates: dict, expected_status: str = None) -> bool:
    """
    Thread-safe update of position fields.
    
    Args:
        symbol: Position symbol
        updates: Dict of fields to update
        expected_status: If provided, only update if current status matches
    
    Returns:
        True if update successful
    """
    # ✅ v10.12 FIX: Silinmiş pozisyonları güncelleme
    with _deleted_positions_lock:
        if symbol in _DELETED_POSITIONS:
            return False
    
    with _global_positions_lock:
        pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
        if not pos:
            return False
        
        if expected_status and pos.get("status") != expected_status:
            return False
        
        updated_pos = pos.copy()
        updated_pos.update(updates)
        updated_pos["update_timestamp"] = time.time()
        _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
        return True

# ============================================================================
# 🔧 FORMAL VERIFICATION FIX-D: SHORTER LOCK TIMEOUT WITH RETRY  
# ============================================================================

@contextmanager
def safe_lock_retry(lock, timeout=5, retries=3, lock_name="unknown"):
    """
    Shorter timeout with multiple retries - better UX than 30s wait.
    """
    last_error = None
    for attempt in range(retries):
        acquired = lock.acquire(timeout=timeout)
        if acquired:
            try:
                yield
            finally:
                lock.release()
            return
        last_error = f"Lock {lock_name} attempt {attempt+1}/{retries} failed"
        _append_log_txt(f"⚠️ {last_error}")
    
    raise TimeoutError(f"Failed to acquire {lock_name} after {retries} attempts ({retries * timeout}s total)")

# ============================================================================
# 🔧 FORMAL VERIFICATION FIX-E: QUEUE OVERFLOW FALLBACK
# ============================================================================

_QUEUE_OVERFLOW_COUNT = 0  # Track for monitoring

# ============================================================================
# 🔧 FORMAL VERIFICATION FIX-F: CENTRALIZED RETRY LIMITS
# ============================================================================

RETRY_LIMITS = {
    "close_order": 5,        # Max retries for close orders
    "sl_tp_update": 3,       # Max retries for SL/TP updates
    "db_write": 5,           # Max retries for DB writes
    "api_call": 3,           # Max retries for API calls
    "ws_reconnect": 10,      # Max WebSocket reconnection attempts
}

STATE_TIMEOUTS = {
    "UPDATING_SL": 60,       # Max seconds in UPDATING_SL state
    "UPDATING_TP": 60,       # Max seconds in UPDATING_TP state
    "CLOSING": 120,          # Max seconds in CLOSING state before retry
}

# ============================================================================
# 🔧 FORMAL VERIFICATION: RESOURCE CLEANUP HELPERS
# ============================================================================

def cleanup_stale_ws_references():
    """Clean up old WebSocket thread references (FIX-G)"""
    global _WS_WATCHDOG
    if "_WS_WATCHDOG" in globals():
        if _WS_WATCHDOG.get("live_thread_object"):
            old_thread = _WS_WATCHDOG["live_thread_object"]
            if hasattr(old_thread, 'is_alive') and not old_thread.is_alive():
                _WS_WATCHDOG["live_thread_object"] = None
                _WS_WATCHDOG["live_ws_app_object"] = None
                _append_log_txt("🧹 Cleaned up stale WS thread references")

# ============================================================================
# 🔧 P0 FIX #2: THREAD POOL FOR ORDER EXECUTION
# Prevents thread exhaustion on mass position closes
# ============================================================================
from concurrent.futures import ThreadPoolExecutor
import atexit

# ============================================================================
# 🔧 IMPROVED: ThreadPoolExecutor with cache_resource for Streamlit stability
# ============================================================================
# This prevents hot-reload deadlocks and ensures singleton behavior

@st.cache_resource
def get_order_executor():
    """
    Singleton ThreadPoolExecutor for order execution.
    Using @st.cache_resource prevents recreation on hot reload.
    """
    executor = ThreadPoolExecutor(max_workers=10, thread_name_prefix="OrderExec")
    return executor

# Global reference for backward compatibility
_ORDER_EXECUTOR = get_order_executor()

def _shutdown_executor():
    """Gracefully shutdown executor on exit"""
    # ✅ CRITICAL FIX: Use wait=False for atexit to prevent Streamlit reload hang
    # wait=True would block Streamlit reload if tasks are pending
    # Pending order tasks are acceptable to cancel on reload (not critical operations)
    try:
        import sys
        executor = get_order_executor()
        
        # Python 3.9+ supports cancel_futures parameter
        if sys.version_info >= (3, 9):
            executor.shutdown(wait=False, cancel_futures=True)
        else:
            executor.shutdown(wait=False)
    except Exception as e:
        # Fallback: try standard shutdown on any error
        try:
            executor = get_order_executor()
            executor.shutdown(wait=False)
        except:
            pass
        _append_log_txt(f"⚠️ Executor shutdown warning: {e}")
    _append_log_txt("🧹 Order Executor kapatıldı.")

atexit.register(_shutdown_executor)

# ============================================================================
# ✅ FIX 8: DUPLICATE THREAD PREVENTION
# Prevents duplicate threads on Streamlit session restart
# ============================================================================
_SESSION_ID = str(uuid.uuid4())[:8]  # Unique ID per session (uuid already imported at top)
_THREADS_STARTED = False  # Flag to prevent duplicate starts

# ============================================================================
# 🆕 YENİ EKLENDİ: Açık Pozisyonlar İçin Fiyat Polling Thread
# ============================================================================
# ✅ v10.18 FIX: Thread state'ini @st.cache_resource ile koru (Streamlit refresh'lerinde sıfırlanmasın)
@st.cache_resource
def _get_position_price_monitor_state():
    return {
        "thread": None,
        "running": False,
        "lock": threading.Lock()
    }

_POSITION_PRICE_MONITOR_STATE = _get_position_price_monitor_state()

# --- YENİ: WS mesajlarını işlemek için sabit bir Thread Havuzu ---
# Kaynak tüketimini önler (Hata 4 Düzeltmesi)
_WS_MESSAGE_PROCESSOR = ThreadPoolExecutor(max_workers=12, thread_name_prefix=f"ws_msg_{_SESSION_ID}")  # ✅ v51 HIZ OPT: 8→12

# ============================================================
# ✅ ASYNC DB WRITER - Trailing SL güncellemelerini non-blocking yapar
# ============================================================

# ✅ CRITICAL FIX: Queue'yu singleton yap - Streamlit reload'da kaybolmasın
@st.cache_resource
def get_db_queue():
    """
    Singleton Queue - Streamlit reload'larında aynı queue'yu döndürür.
    Bu sayede yeni thread eski queue'yu dinlemeye devam eder.
    """
    return Queue(maxsize=2000)

_DB_WRITE_QUEUE = get_db_queue()  # ✅ Her reload'da aynı queue döner

# ✅ CRITICAL FIX: Thread referansını da singleton yap
@st.cache_resource
def get_db_writer_state():
    """
    Singleton state container for DB writer thread.
    Survives Streamlit reloads.
    """
    return {
        "thread": None,
        "running": False
    }

_DB_WRITER_STATE = get_db_writer_state()

def _db_writer_worker():
    """
    Arka planda çalışan DB yazıcı thread.
    Queue'dan pozisyon güncellemelerini alıp DB'ye yazar.
    
    ✅ PERFORMANCE OPTIMIZATION: Persistent connection kullanır
    Her işlemde yeni connection açıp kapatmak yerine, thread yaşadığı sürece
    tek bir connection kullanır. Bu SL/TP latency'sini %90+ azaltır.
    """
    _DB_WRITER_STATE["running"] = True
    
    # ✅ CRITICAL: Persistent connection - thread başlangıcında bir kez aç
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE, timeout=30.0, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL")  # WAL mode bir kez ayarla
        _append_log_txt("🔧 Async DB Writer başlatıldı (Persistent connection)")
    except Exception as e:
        _append_log_txt(f"❌ DB Writer connection failed: {e}")
        _DB_WRITER_STATE["running"] = False
        return
    
    while _DB_WRITER_STATE["running"]:
        try:
            # Queue'dan pozisyon al (1 saniye timeout)
            item = _DB_WRITE_QUEUE.get(timeout=1.0)
            
            if item is None:  # Stop sinyali
                break
            
            symbol, pos, priority = item
            
            # ✅ FIX #1: OPTIMISTIC LOCKING - Prevent zombie data race
            # Problem: Async queue item might be stale (written before sync write)
            # Solution: Only write if timestamp is newer than DB version
            queue_timestamp = pos.get('update_timestamp', 0.0)
            
            # DB'ye yaz (retry mekanizmalı)
            # ✅ PERFORMANCE: Mevcut connection'ı kullan (NO disk I/O!)
            max_attempts = 3
            for attempt in range(max_attempts):
                try:
                    # ✅ Use persistent connection (no 'with get_db_conn()')
                    conn.execute("BEGIN IMMEDIATE")
                    c = conn.cursor()
                    
                    # ✅ FIX #1: Check current DB timestamp first
                    c.execute("SELECT update_timestamp FROM positions WHERE symbol = ?", (symbol,))
                    row = c.fetchone()
                    db_timestamp = row[0] if row else 0.0
                    
                    # ✅ CRITICAL: Only write if queue data is newer
                    if queue_timestamp > db_timestamp:
                        c.execute("""
                            INSERT OR REPLACE INTO positions 
                            (symbol, side, entry_price, qty, sl_price, tp_price, status, retry_count, update_timestamp)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            symbol, pos['side'], float(pos['entry_price']),
                            float(pos['qty']), float(pos['sl']), float(pos['tp']),
                            pos.get('status', 'OPEN'), pos.get('retry_count', 0),
                            queue_timestamp
                        ))
                        conn.commit()
                        # _append_log_txt(f"✅ VERSIONED WRITE: {symbol} updated (ts: {queue_timestamp:.3f})")
                    else:
                        # Stale data - discard
                        conn.rollback()
                        _append_log_txt(f"⚠️ STALE DATA DISCARDED: {symbol} (queue: {queue_timestamp:.3f}, db: {db_timestamp:.3f})")
                    
                    break  # Başarılı (either written or discarded)
                    
                except sqlite3.OperationalError as e:
                    conn.rollback()  # ✅ CRITICAL: Rollback to keep connection clean
                    if "database is locked" in str(e) and attempt < max_attempts - 1:
                        time.sleep(0.05 * (attempt + 1))  # 50ms, 100ms, 150ms backoff
                    else:
                        _append_log_txt(f"❌ DB ASYNC WRITE FAILED: {symbol} - {e}")
                except Exception as e:
                    conn.rollback()  # ✅ CRITICAL: Rollback on any error
                    _append_log_txt(f"❌ DB ASYNC WRITE ERROR: {symbol} - {e}")
                    break
                    
            _DB_WRITE_QUEUE.task_done()
            
        except Exception as e:
            if "Empty" not in str(type(e).__name__):
                _append_log_txt(f"⚠️ DB Writer Worker Error: {e}")
    
    # ✅ CRITICAL: Close connection when thread exits
    if conn:
        try:
            conn.close()
            _append_log_txt("🔧 Async DB Writer stopped (Connection closed)")
        except Exception:
            pass

def _start_db_writer():
    """DB writer thread'ini başlat - Singleton pattern ile"""
    current_thread = _DB_WRITER_STATE.get("thread")
    
    if current_thread is None or not current_thread.is_alive():
        _DB_WRITER_STATE["running"] = True
        new_thread = threading.Thread(
            target=_db_writer_worker, 
            daemon=True, 
            name="AsyncDBWriter"
        )
        new_thread.start()
        _DB_WRITER_STATE["thread"] = new_thread
        # Log message moved to _db_writer_worker() after connection opens

def _stop_db_writer():
    """DB writer thread'ini durdur"""
    _DB_WRITER_STATE["running"] = False
    _DB_WRITE_QUEUE.put(None)  # Stop sinyali
    current_thread = _DB_WRITER_STATE.get("thread")
    if current_thread and current_thread.is_alive():
        current_thread.join(timeout=3)
        _append_log_txt("🔧 Async DB Writer durduruldu")

# ============================================================

import atexit
def _cleanup_thread_pool():
    """Uygulama kapanırken thread havuzunu temizle"""
    try:
        try:
            if sys.version_info >= (3, 9):
                _WS_MESSAGE_PROCESSOR.shutdown(wait=False, cancel_futures=True)
            else:
                _WS_MESSAGE_PROCESSOR.shutdown(wait=False)
        except TypeError:
            _WS_MESSAGE_PROCESSOR.shutdown(wait=False)
        _append_log_txt("🧹 Thread havuzu temizlendi")
    except Exception as e:
        _append_log_txt(f"UYARI: Thread havuzu temizleme hatası: {e}")

atexit.register(_cleanup_thread_pool)
atexit.register(_stop_db_writer)  # ✅ DB Writer'ı da temizle
# YENİ KİLİT (WS YARIŞ DURUMU ÖNLEME)
_CHECK_LOCKS = {} 
_CHECK_LOCKS_LOCK = threading.Lock() # ✅ YENİ: Bu sözlüğü koruyacak kilit

DB_FILE = "atlas_trader.db"
LOG_TXT="atlas_trader.log"
CONFIG_FILE = "atlas_config.json"

# --- YENİ: Pozisyon düzeltme thread kontrolü için ---
_POSITION_FIX_THREAD = {"thread": None, "stop": False}

def now_tr_str(fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    return pd.Timestamp.now(tz="UTC").tz_convert(TR).strftime(fmt)

def _rerun():
    try:
        st.rerun()
    except Exception:
        try:
            st.experimental_rerun()
        except Exception:
            pass
            
# ---------------- Ayar Kalıcılığı (5. İyileştirme) ----------------
# ---------------- Log helpers (v3 - SQLite) ----------------
# v10: LOG DEDUPLICATION EKLENDI (5 saniye)
# ✅ v17: SAMPLED LOGGING - Sık logları %1-5 örnekle
_log_dedup_cache = {}
_log_lock = threading.Lock()
_log_sample_counters = {}  # ✅ v17: Örnekleme sayaçları

def _sampled_log(line: str, sample_rate: int = 100, category: str = "default"):
    """
    ✅ v17: Örneklemeli loglama - UI kilitlenmesini önler
    sample_rate=100 → Her 100 çağrıdan 1'i loglanır (%1)
    sample_rate=20 → Her 20 çağrıdan 1'i loglanır (%5)
    sample_rate=1 → Her çağrı loglanır (%100) - kritik loglar için
    """
    global _log_sample_counters
    
    with _log_lock:
        if category not in _log_sample_counters:
            _log_sample_counters[category] = 0
        _log_sample_counters[category] += 1
        
        if _log_sample_counters[category] >= sample_rate:
            _log_sample_counters[category] = 0
            _append_log_txt(f"{line} [sampled 1/{sample_rate}]")

def _append_log_txt(line: str):
    """
    ✅ v10 HYBRID: Log Deduplication (5 saniye) + Rotation
    - Aynı mesaj 5 saniye içinde tekrar gelmezse yazılır
    - RotatingFileHandler: max 10MB per file, 5 backups = 50MB total
    """
    global _log_dedup_cache
    
    try:
        import logging
        from logging.handlers import RotatingFileHandler
        
        current_time = time.time()
        
        # v10: Log Spam Filtresi
        with _log_lock:
            # Timestamp hariç içeriğe bak
            content_signature = hash(line.split(":", 1)[-1] if ":" in line else line)
            
            last_time = _log_dedup_cache.get(content_signature, 0)
            
            # 5 saniye içinde aynı mesaj geldiyse yazma
            if current_time - last_time < 5.0:
                return
            
            _log_dedup_cache[content_signature] = current_time
            
            # Cache temizliği (1000 mesajı aşınca)
            if len(_log_dedup_cache) > 1000:
                _log_dedup_cache = {k:v for k,v in _log_dedup_cache.items() 
                                   if current_time - v < 10.0}
        
        # Setup rotating logger (lazy init)
        if not hasattr(_append_log_txt, '_logger'):
            _append_log_txt._logger = logging.getLogger('ATLAS_v10')
            _append_log_txt._logger.setLevel(logging.INFO)
            
            # Remove existing handlers
            _append_log_txt._logger.handlers.clear()
            
            # Add rotating file handler
            handler = RotatingFileHandler(
                LOG_TXT,
                maxBytes=10*1024*1024,  # 10 MB
                backupCount=5,  # Keep 5 old files
                encoding='utf-8'
            )
            formatter = logging.Formatter('%(message)s')
            handler.setFormatter(formatter)
            _append_log_txt._logger.addHandler(handler)
        
        _append_log_txt._logger.info(line.rstrip("\n"))
        
    except (IOError, OSError) as e:
        import sys
        print(f"[LOG FILE ERROR] {type(e).__name__}: {line}", file=sys.stderr)
    except Exception as e:
        import sys
        print(f"[LOG UNEXPECTED ERROR] {type(e).__name__}: {line}", file=sys.stderr)
def _load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            _append_log_txt(f"HATA: Config yüklenemedi: {e}")
            return {}
    return {}

def _save_config(config: dict):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4)
    except Exception as e:
        _append_log_txt(f"HATA: Config kaydedilemedi: {e}")

_INITIAL_CONFIG = _load_config()
_progress_bar.progress(40, text="Konfigürasyon yüklendi...")

# ==================== YENİ DÜZELTME FONKSİYONLARI ====================
def fix_stuck_positions():
    """
    UPDATING_SL/TP durumunda takılı kalan pozisyonları otomatik düzelt
    
    ✅ FIX #4: Also retries stuck CLOSING positions (silent failures)
    Bu fonksiyon hem manuel hem de otomatik olarak çağrılabilir
    """
    try:
        with get_db_conn() as conn:
            c = conn.cursor()
            
            # ✅ FIX #4: Also check CLOSING positions stuck for too long
            # Problem: Timeout + zombie check fail → stuck CLOSING forever
            # Solution: Reset to OPEN after timeout so SL/TP check can retry
            
            # Takılmış pozisyonları tespit et
            sixty_seconds_ago = time.time() - 60
            c.execute("""
                    SELECT symbol, status, retry_count 
                    FROM positions 
                    WHERE status IN ('UPDATING_SL', 'UPDATING_TP', 'CLOSING')
                    AND (retry_count > 5 OR update_timestamp < ? OR update_timestamp IS NULL)
            """, (sixty_seconds_ago,))
                
            stuck_positions = c.fetchall()
            
            if stuck_positions:
                _append_log_txt(f"⚠️ AUTO-FIX: {len(stuck_positions)} takılmış pozisyon bulundu!")
                
                current_time = time.time()
                sixty_seconds_ago = current_time - 60
                
                # UPDATING: Retry count 5'ten fazla VEYA 60 saniyeden eski olanları düzelt
                c.execute("""
                    UPDATE positions 
                    SET status = 'OPEN', retry_count = 0, update_timestamp = ? 
                    WHERE status IN ('UPDATING_SL', 'UPDATING_TP') 
                    AND (retry_count > 5 OR update_timestamp < ? OR update_timestamp IS NULL)
                """, (current_time, sixty_seconds_ago))
                
                affected_updating = c.rowcount
                
                # ✅ FIX #4: CLOSING: Retry count 5'ten fazla VEYA 60 saniyeden eski olanları OPEN'a döndür
                # This gives them another chance (SL/TP will trigger again if needed)
                c.execute("""
                    UPDATE positions
                    SET status = 'OPEN', retry_count = 0, update_timestamp = ?
                    WHERE status = 'CLOSING'
                    AND (retry_count >= 5 OR update_timestamp < ? OR update_timestamp IS NULL)
                """, (current_time, sixty_seconds_ago))
                
                affected_closing = c.rowcount
                
                total_affected = affected_updating + affected_closing
                
                if total_affected > 0:
                    if affected_updating > 0:
                        _append_log_txt(f"✅ AUTO-FIX: {affected_updating} UPDATING pozisyon düzeltildi!")
                    if affected_closing > 0:
                        _append_log_txt(f"✅ AUTO-FIX: {affected_closing} CLOSING pozisyon yeniden denenmek üzere OPEN'a döndürüldü!")
                
                # ✅ v10.36 FIX: DB→RAM SYNC HER ZAMAN ÇALIŞMALI!
                # total_affected'dan bağımsız - DB'de olan ama RAM'de olmayan pozisyonları sync et
                
                # DB'deki tüm açık pozisyonları al
                c.execute("""
                    SELECT symbol, side, entry_price, qty, sl_price, tp_price, status, retry_count, update_timestamp
                    FROM positions
                    WHERE status NOT IN ('CLOSED', 'FAILED_CLOSE')
                """)
                
                db_positions = c.fetchall()
                
                # ✅ v10.36: RAM'i DB ile senkronize et - KOŞULSUZ!
                with safe_lock(_global_positions_lock, lock_name="fix_stuck_surgical"):
                    for row in db_positions:
                        symbol = row[0]
                        db_pos = {
                            "side": row[1],
                            "entry_price": D(str(row[2])),
                            "qty": D(str(row[3])),
                            "sl": D(str(row[4])),
                            "tp": D(str(row[5])),
                            "status": row[6],
                            "retry_count": row[7],
                            "update_timestamp": row[8] if row[8] else time.time()
                        }
                        
                        # RAM'de var mı kontrol et
                        if symbol in _GLOBAL_DATA_STORE["positions"]:
                            ram_pos = _GLOBAL_DATA_STORE["positions"][symbol]
                            ram_status = ram_pos.get("status", "")
                            
                            # ✅ DB her zaman MASTER - RAM'i güncelle
                            # (RESERVING ve PENDING_BUY hariç - bunlar geçici)
                            if ram_status not in ("RESERVING", "PENDING_BUY"):
                                if ram_status != db_pos["status"]:
                                    _GLOBAL_DATA_STORE["positions"][symbol] = db_pos
                                    _append_log_txt(f"✅ RAM SYNC: {symbol} {ram_status} → {db_pos['status']}")
                        else:
                            # RAM'de yok - DB'den ekle
                            _GLOBAL_DATA_STORE["positions"][symbol] = db_pos
                            _append_log_txt(f"✅ RAM SYNC FROM DB: {symbol} eklendi → {db_pos['status']}")
                
                return total_affected > 0  # Takılmış pozisyon düzeltildiyse True
            
        return False
        
    except Exception as e:
        _append_log_txt(f"❌ AUTO-FIX HATA: Pozisyon düzeltme hatası: {e}")
        return False

def check_and_fix_stuck_positions_loop():
    """
    Her 60 saniyede bir takılmış pozisyonları kontrol eden background thread
    + DB→RAM senkronizasyonu (v10.35)
    """
    _append_log_txt("AUTO-FIX: Pozisyon kontrol thread'i başlatıldı")
    
    while not _POSITION_FIX_THREAD.get("stop", False):
        try:
            time.sleep(60)  # Her dakika kontrol et
            
            # Thread'in çalışmaya devam ettiğini belirt
            if _POSITION_FIX_THREAD.get("stop", False):
                break
            
            # Takılmış pozisyonları düzelt
            if fix_stuck_positions():
                _append_log_txt("AUTO-FIX: Takılmış pozisyonlar başarıyla düzeltildi")
            
            # ✅ v10.35: DB→RAM senkronizasyonu
            # RAM'de olmayan ama DB'de olan pozisyonları RAM'e ekle
            try:
                with get_db_conn() as conn:
                    c = conn.cursor()
                    c.execute("""
                        SELECT symbol, side, entry_price, qty, sl_price, tp_price, status, retry_count, update_timestamp
                        FROM positions 
                        WHERE status NOT IN ('CLOSED', 'FAILED_CLOSE')
                    """)
                    db_positions = c.fetchall()
                    
                    with _global_positions_lock:
                        synced_count = 0
                        for row in db_positions:
                            symbol = row[0]
                            if symbol not in _GLOBAL_DATA_STORE["positions"]:
                                _GLOBAL_DATA_STORE["positions"][symbol] = {
                                    "side": row[1],
                                    "entry_price": D(str(row[2])),
                                    "qty": D(str(row[3])),
                                    "sl": D(str(row[4])),
                                    "tp": D(str(row[5])),
                                    "status": row[6],
                                    "retry_count": row[7],
                                    "update_timestamp": row[8] if row[8] else time.time()
                                }
                                synced_count += 1
                        
                        if synced_count > 0:
                            _append_log_txt(f"✅ DB→RAM SYNC: {synced_count} pozisyon RAM'e eklendi")
            except Exception as e:
                _append_log_txt(f"⚠️ DB→RAM SYNC HATA: {e}")
            
        except Exception as e:
            _append_log_txt(f"AUTO-FIX HATA: Thread hatası: {e}")
            # Hata durumunda thread'i devam ettir
            continue
            
    _append_log_txt("AUTO-FIX: Pozisyon kontrol thread'i durduruldu")

def start_position_fix_thread():
    """
    Pozisyon düzeltme thread'ini başlat
    """
    # Mevcut thread'i kontrol et
    if _POSITION_FIX_THREAD.get("thread") and _POSITION_FIX_THREAD["thread"].is_alive():
        _append_log_txt("AUTO-FIX: Thread zaten çalışıyor, yeni thread başlatılmadı")
        return
    
    # Önceki thread varsa temizle
    if _POSITION_FIX_THREAD.get("thread"):
        try:
            _POSITION_FIX_THREAD["stop"] = True
            _POSITION_FIX_THREAD["thread"].join(timeout=2.0)
        except Exception:
            pass
    
    # Yeni thread başlat
    _POSITION_FIX_THREAD["stop"] = False
    _POSITION_FIX_THREAD["thread"] = threading.Thread(
        target=check_and_fix_stuck_positions_loop, 
        daemon=True,
        name="PositionFixThread"
    )
    _POSITION_FIX_THREAD["thread"].start()
    _append_log_txt("AUTO-FIX: Pozisyon kontrol thread'i başlatıldı")

def stop_position_fix_thread():
    """
    Pozisyon düzeltme thread'ini durdur
    """
    _POSITION_FIX_THREAD["stop"] = True
    if _POSITION_FIX_THREAD.get("thread") and _POSITION_FIX_THREAD["thread"].is_alive():
        _POSITION_FIX_THREAD["thread"].join(timeout=5.0)
    _append_log_txt("AUTO-FIX: Pozisyon kontrol thread'i durduruldu")

def update_position_status_with_timeout(symbol: str, new_status: str, timeout: int = 30):
    """
    Pozisyon durumunu timeout koruması ile güncelle
    """
    try:
        with get_db_conn() as conn:
            c = conn.cursor()
            
            # Mevcut durumu al
            c.execute("SELECT status, retry_count FROM positions WHERE symbol = ?", (symbol,))
            row = c.fetchone()
            
            if not row:
                return False
            
            current_status = row[0]
            retry_count = row[1] or 0
            
            # UPDATING durumundan çıkış
            if current_status in ['UPDATING_SL', 'UPDATING_TP'] and new_status == 'OPEN':
                c.execute("""
                    UPDATE positions 
                    SET status = ?, retry_count = 0 
                    WHERE symbol = ?
                """, (new_status, symbol))
                _append_log_txt(f"✅ {symbol} durumu {current_status} -> {new_status} güncellendi")
                
            # UPDATING durumuna giriş
            elif new_status in ['UPDATING_SL', 'UPDATING_TP']:
                c.execute("""
                    UPDATE positions 
                    SET status = ?, retry_count = retry_count + 1 
                    WHERE symbol = ?
                """, (new_status, symbol))
                
                # Retry limiti kontrolü
                if retry_count + 1 > 5:
                    c.execute("""
                        UPDATE positions 
                        SET status = 'OPEN', retry_count = 0 
                        WHERE symbol = ?
                    """, (symbol,))
                    _append_log_txt(f"⚠️ {symbol} için {new_status} 5 denemeden sonra başarısız, OPEN'a dönüldü")
                    return False
            
            else:
                c.execute("""
                    UPDATE positions 
                    SET status = ? 
                    WHERE symbol = ?
                """, (new_status, symbol))
            
            return True
            
    except Exception as e:
        _append_log_txt(f"HATA: {symbol} durum güncelleme hatası: {e}")
        return False

# ==================== DÜZELTME FONKSİYONLARI SONU ====================

@contextmanager
def get_db_conn():
    conn = None
    acquired = False
    max_retries = 3
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            # ✅ BUG FIX: Lock timeout artırıldı 10s → 15s
            acquired = _db_lock.acquire(timeout=15.0)
            if not acquired:
                retry_count += 1
                if retry_count < max_retries:
                    _append_log_txt(f"UYARI: DB lock alınamadı, deneme {retry_count}/{max_retries}")
                    time.sleep(0.5)
                    continue
                raise sqlite3.OperationalError("DB lock alınamadı (10sn timeout)")
            
            # ✅ BUG FIX: DB timeout artırıldı 15s → 30s
            conn = sqlite3.connect(DB_FILE, timeout=30.0, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            yield conn
            conn.commit()
            break
            
        except sqlite3.OperationalError as e:
            # ✅ DÜZELTME 3: Database locked hatası için retry
            if "database is locked" in str(e) and retry_count < max_retries:
                retry_count += 1
                _append_log_txt(f"UYARI: Database locked, deneme {retry_count}/{max_retries}")
                if conn:
                    try:
                        conn.close()
                    except sqlite3.Error as close_err:
                        _append_log_txt(f"[WARN] DB Close Hatası: {type(close_err).__name__} - {close_err}")
                    conn = None
                if acquired:
                    try:
                        _db_lock.release()
                    except RuntimeError:
                        pass
                    except Exception as release_err:
                        _append_log_txt(f"[WARN] Lock Release Hatası: {type(release_err).__name__} - {release_err}")
                    acquired = False
                time.sleep(1.0)
                continue
            else:
                _append_log_txt(f"[ERROR] SQLite Operational Error: {type(e).__name__} - {e}")
            raise
            
        except Exception as e:
            if conn:
                try:
                    conn.rollback()
                except sqlite3.Error as rollback_err:
                    _append_log_txt(f"[WARN] Rollback Hatası: {type(rollback_err).__name__} - {rollback_err}")
            _append_log_txt(f"[ERROR] DB İşlemi Başarısız: {type(e).__name__} - {e}")
            raise
            
        finally:
            # ✅ DÜZELTME 4: Güvenli connection close
            if conn:
                try:
                    conn.close()
                except sqlite3.Error as close_err:
                    _append_log_txt(f"[WARN] Finally DB Close Hatası: {type(close_err).__name__} - {close_err}")
            # ✅ DÜZELTME 5: Güvenli lock release
            if acquired:
                try:
                    if _db_lock.locked():
                        _db_lock.release()
                except RuntimeError:
                    # Lock zaten release edilmişse hata verme
                    pass
                except Exception as e:
                    _append_log_txt(f"[WARN] Finally Lock Release Hatası: {type(e).__name__} - {e}")

def _append_trade_log(row: dict):
    _append_log_txt(f"[{row.get('ts_tr','')}] {row.get('exchange','')} {row.get('symbol','')} {row.get('side','')} "
                    f"{row.get('status','')} exec={row.get('executed_qty','')}, quote={row.get('cumm_quote','')}, "
                    f"avg={row.get('avg_price','')}, ref={row.get('ref_price','')}, slip%={row.get('slippage_pct','')} "
                    f"order={row.get('order_id','')} note={row.get('note','')}")
    try:
        with get_db_conn() as conn: # YENİ GÜVENLİ YAPI
            c = conn.cursor()
            # --- DÜZELTME: Orijinal kod (v7'den) geri eklendi ---
            fieldnames=["ok","ts_tr","ts_utc","exchange","symbol","side","status","executed_qty","cumm_quote","avg_price","ref_price","slippage_pct","order_id","note", "client_order_id"]
            log_data = {k: row.get(k, '') for k in fieldnames}
            columns = ', '.join(log_data.keys()); placeholders = ', '.join('?' * len(log_data))
            try:
                 c.execute("SELECT client_order_id FROM trade_logs LIMIT 1")
            except sqlite3.OperationalError:
                 c.execute("ALTER TABLE trade_logs ADD COLUMN client_order_id TEXT")

            c.execute(f"INSERT INTO trade_logs ({columns}) VALUES ({placeholders})", tuple(log_data.values()))
            # --- DÜZELTME SONU ---
    except sqlite3.Error as e:
         _append_log_txt(f"[WARN] DB Log Hatası: {type(e).__name__} - {e}")
    except Exception as e:
         _append_log_txt(f"[ERROR] Trade Log Beklenmeyen Hata: {type(e).__name__} - {e}")
# ---------------- SQLite DB Helpers (v3) ----------------
def init_db():
    with get_db_conn() as conn: # YENİ GÜVENLİ YAPI
        c = conn.cursor()
        
        # ✅ FIX 5: WAL MODE - Concurrent read/write, backup friendly
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("PRAGMA synchronous=NORMAL")  # Performance boost
        _append_log_txt("🔧 DB: WAL mode enabled (concurrent access)")
        
        # --- DÜZELTME: Orijinal kod (v7'den) geri eklendi ---
        c.execute("""
        CREATE TABLE IF NOT EXISTS positions (
            symbol TEXT PRIMARY KEY, side TEXT NOT NULL, entry_price REAL NOT NULL,
            qty REAL NOT NULL, sl_price REAL NOT NULL, tp_price REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'OPEN',
            retry_count INTEGER DEFAULT 0,
            update_timestamp REAL DEFAULT 0.0
        )""")
        
        # ✅ FIX #1: Add update_timestamp column if missing (migration)
        try:
            c.execute("SELECT update_timestamp FROM positions LIMIT 1")
        except sqlite3.OperationalError:
            _append_log_txt("🔧 DB MIGRATION: Adding update_timestamp column")
            c.execute("ALTER TABLE positions ADD COLUMN update_timestamp REAL DEFAULT 0.0")
        try:
            c.execute("SELECT retry_count FROM positions LIMIT 1")
        except sqlite3.OperationalError:
            c.execute("ALTER TABLE positions ADD COLUMN retry_count INTEGER DEFAULT 0")
            
        c.execute("""
        CREATE TABLE IF NOT EXISTS trade_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ok TEXT, ts_tr TEXT, ts_utc TEXT,
            exchange TEXT, symbol TEXT, side TEXT, status TEXT, executed_qty TEXT,
            cumm_quote TEXT, avg_price TEXT, ref_price TEXT, slippage_pct TEXT,
            order_id TEXT, note TEXT,
            client_order_id TEXT
        )""")
        try:
            c.execute("SELECT client_order_id FROM trade_logs LIMIT 1")
        except sqlite3.OperationalError:
            c.execute("ALTER TABLE trade_logs ADD COLUMN client_order_id TEXT")
        # --- DÜZELTME SONU ---
        
        # ═══════════════════════════════════════════════════════════════════════
        # ✅ v17: Trade Analytics Tablosu
        # ═══════════════════════════════════════════════════════════════════════
        c.execute("""
        CREATE TABLE IF NOT EXISTS trade_analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            side TEXT NOT NULL,
            entry_time TEXT NOT NULL,
            entry_price REAL NOT NULL,
            entry_score INTEGER,
            entry_rsi_15m REAL,
            entry_rsi_1h REAL,
            entry_rsi_4h REAL,
            entry_adx_15m REAL,
            entry_adx_1h REAL,
            entry_adx_4h REAL,
            entry_macd_hist REAL,
            entry_macd_rising INTEGER,
            entry_volume_ratio REAL,
            entry_bb_position REAL,
            entry_ema_aligned INTEGER,
            entry_trend_score REAL,
            entry_reg_score REAL,
            entry_regime TEXT,
            trade_type TEXT,
            sl_pct REAL,
            tp_pct REAL,
            exit_time TEXT,
            exit_price REAL,
            exit_reason TEXT,
            pnl_pct REAL,
            r_multiple REAL,
            duration_minutes INTEGER,
            status TEXT DEFAULT 'OPEN',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        
        # Indexler
        try:
            c.execute("CREATE INDEX IF NOT EXISTS idx_ta_symbol ON trade_analytics(symbol)")
            c.execute("CREATE INDEX IF NOT EXISTS idx_ta_status ON trade_analytics(status)")
            c.execute("CREATE INDEX IF NOT EXISTS idx_ta_regime ON trade_analytics(entry_regime)")
        except:
            pass
        
        # ✅ v40.1: ADX kolonları migration (mevcut DB'ler için)
        try:
            c.execute("ALTER TABLE trade_analytics ADD COLUMN entry_adx_15m REAL")
        except sqlite3.OperationalError:
            pass  # Kolon zaten var
        try:
            c.execute("ALTER TABLE trade_analytics ADD COLUMN entry_adx_1h REAL")
        except sqlite3.OperationalError:
            pass  # Kolon zaten var
        try:
            c.execute("ALTER TABLE trade_analytics ADD COLUMN entry_adx_4h REAL")
        except sqlite3.OperationalError:
            pass  # Kolon zaten var
        
        # ✅ v40.2: Ek analitik kolonları migration
        try:
            c.execute("ALTER TABLE trade_analytics ADD COLUMN entry_macd_hist REAL")
        except sqlite3.OperationalError:
            pass
        try:
            c.execute("ALTER TABLE trade_analytics ADD COLUMN entry_macd_rising INTEGER")
        except sqlite3.OperationalError:
            pass
        try:
            c.execute("ALTER TABLE trade_analytics ADD COLUMN entry_volume_ratio REAL")
        except sqlite3.OperationalError:
            pass
        try:
            c.execute("ALTER TABLE trade_analytics ADD COLUMN entry_bb_position REAL")
        except sqlite3.OperationalError:
            pass
        try:
            c.execute("ALTER TABLE trade_analytics ADD COLUMN entry_ema_aligned INTEGER")
        except sqlite3.OperationalError:
            pass
        try:
            c.execute("ALTER TABLE trade_analytics ADD COLUMN entry_trend_score REAL")
        except sqlite3.OperationalError:
            pass
        try:
            c.execute("ALTER TABLE trade_analytics ADD COLUMN entry_reg_score REAL")
        except sqlite3.OperationalError:
            pass
        
        _append_log_txt("🔧 DB: Trade Analytics tablosu hazır")
            
    # conn.commit() ve conn.close() SİLİNDİ

# ═══════════════════════════════════════════════════════════════════════
# ✅ v17: Trade Analytics Fonksiyonları
# ═══════════════════════════════════════════════════════════════════════

def save_trade_analytics_entry(symbol: str, entry_price: float, entry_score: int,
                               rsi_15m: float, rsi_1h: float, rsi_4h: float,
                               adx_15m: float, adx_1h: float, adx_4h: float,
                               macd_hist: float, macd_rising: int, volume_ratio: float,
                               bb_position: float, ema_aligned: int, trend_score: float, reg_score: float,
                               regime: str, trade_type: str, sl_pct: float, tp_pct: float) -> int:
    """Trade entry analytics kaydı - v40.2: Tüm indikatörler eklendi"""
    try:
        with get_db_conn() as conn:
            c = conn.cursor()
            entry_time = datetime.now(TZ_TR).isoformat()
            c.execute("""
                INSERT INTO trade_analytics 
                (symbol, side, entry_time, entry_price, entry_score, entry_rsi_15m, 
                 entry_rsi_1h, entry_rsi_4h, entry_adx_15m, entry_adx_1h, entry_adx_4h,
                 entry_macd_hist, entry_macd_rising, entry_volume_ratio, entry_bb_position,
                 entry_ema_aligned, entry_trend_score, entry_reg_score,
                 entry_regime, trade_type, sl_pct, tp_pct, status)
                VALUES (?, 'LONG', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'OPEN')
            """, (symbol, entry_time, entry_price, entry_score, rsi_15m, rsi_1h, rsi_4h,
                  adx_15m, adx_1h, adx_4h, macd_hist, macd_rising, volume_ratio, bb_position,
                  ema_aligned, trend_score, reg_score, regime, trade_type, sl_pct, tp_pct))
            trade_id = c.lastrowid
            _append_log_txt(f"📊 Analytics Entry: {symbol} ID={trade_id} Score={entry_score} Regime={regime}")
            return trade_id
    except Exception as e:
        _append_log_txt(f"⚠️ Analytics Entry Error: {e}")
        return -1

def close_trade_analytics(symbol: str, exit_price: float, exit_reason: str) -> dict:
    """Trade kapat ve PnL hesapla"""
    try:
        with get_db_conn() as conn:
            c = conn.cursor()
            
            # Açık trade'i bul
            c.execute("""
                SELECT id, entry_time, entry_price, entry_score, entry_regime, sl_pct 
                FROM trade_analytics 
                WHERE symbol = ? AND status = 'OPEN' 
                ORDER BY entry_time DESC LIMIT 1
            """, (symbol,))
            
            row = c.fetchone()
            if not row:
                return {}
            
            trade_id, entry_time_str, entry_price, entry_score, regime, sl_pct = row
            
            # Metrikleri hesapla
            entry_time = datetime.fromisoformat(entry_time_str)
            exit_time = datetime.now(TZ_TR)
            
            pnl_pct = ((exit_price - entry_price) / entry_price) * 100
            duration_minutes = int((exit_time - entry_time).total_seconds() / 60)
            r_multiple = pnl_pct / sl_pct if sl_pct and sl_pct > 0 else 0
            
            # Güncelle
            c.execute("""
                UPDATE trade_analytics SET
                    exit_time = ?,
                    exit_price = ?,
                    exit_reason = ?,
                    pnl_pct = ?,
                    r_multiple = ?,
                    duration_minutes = ?,
                    status = 'CLOSED'
                WHERE id = ?
            """, (exit_time.isoformat(), exit_price, exit_reason,
                  round(pnl_pct, 4), round(r_multiple, 4), duration_minutes, trade_id))
            
            emoji = "💰" if pnl_pct >= 0 else "💸"
            _append_log_txt(f"📊 Analytics Close: {symbol} {emoji} PnL={pnl_pct:+.2f}% R={r_multiple:+.2f} Reason={exit_reason}")
            
            # ✅ v53.49: Kayıp bazlı dinamik cooldown
            if pnl_pct < 0:
                _set_loss_cooldown(symbol, pnl_pct)
            
            return {
                'symbol': symbol,
                'pnl_pct': pnl_pct,
                'r_multiple': r_multiple,
                'duration_minutes': duration_minutes,
                'exit_reason': exit_reason,
                'entry_score': entry_score,
                'entry_regime': regime
            }
    except Exception as e:
        _append_log_txt(f"⚠️ Analytics Close Error: {e}")
        return {}

def calculate_performance_metrics(last_n: int = None, regime: str = None, symbol: str = None) -> dict:
    """
    Performans metriklerini hesapla
    ✅ v17: 30 saniyelik cache eklendi (performans optimizasyonu)
    """
    # ✅ v17: Cache kontrolü (30 saniye TTL)
    cache_key = f"perf_metrics_{last_n}_{regime}_{symbol}"
    cached = _GLOBAL_DATA_STORE.get("_perf_metrics_cache", {})
    if cache_key in cached:
        cache_time, cache_data = cached[cache_key]
        if time.time() - cache_time < 30:  # 30 saniye cache
            return cache_data
    
    try:
        with get_db_conn() as conn:
            query = "SELECT pnl_pct, r_multiple, entry_score, entry_regime FROM trade_analytics WHERE status = 'CLOSED'"
            params = []
            
            if regime:
                query += " AND entry_regime = ?"
                params.append(regime)
            if symbol:
                query += " AND symbol = ?"
                params.append(symbol)
            
            query += " ORDER BY exit_time DESC"
            
            if last_n:
                query += f" LIMIT {last_n}"
            
            df = pd.read_sql(query, conn, params=params)
            
            if len(df) == 0:
                return {}
            
            total_trades = len(df)
            winning_trades = len(df[df['pnl_pct'] > 0])
            losing_trades = len(df[df['pnl_pct'] <= 0])
            
            win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
            
            winners = df[df['pnl_pct'] > 0]['pnl_pct']
            losers = df[df['pnl_pct'] <= 0]['pnl_pct']
            
            avg_win = float(winners.mean()) if len(winners) > 0 else 0
            avg_loss = float(abs(losers.mean())) if len(losers) > 0 else 0
            
            # Expectancy
            win_rate_decimal = win_rate / 100
            loss_rate_decimal = 1 - win_rate_decimal
            expectancy = (win_rate_decimal * avg_win) - (loss_rate_decimal * avg_loss)
            
            # Max consecutive loss
            pnl_list = df['pnl_pct'].tolist()
            max_consec_loss = 0
            current_streak = 0
            for pnl in pnl_list:
                if pnl <= 0:
                    current_streak += 1
                    max_consec_loss = max(max_consec_loss, current_streak)
                else:
                    current_streak = 0
            
            result = {
                'total_trades': total_trades,
                'winning_trades': winning_trades,
                'losing_trades': losing_trades,
                'win_rate': round(win_rate, 2),
                'avg_win_pct': round(avg_win, 4),
                'avg_loss_pct': round(avg_loss, 4),
                'expectancy': round(expectancy, 4),
                'avg_r_multiple': round(float(df['r_multiple'].mean()), 4),
                'max_consecutive_loss': max_consec_loss,
                'total_pnl_pct': round(float(df['pnl_pct'].sum()), 4)
            }
            
            # ✅ v17: Cache'e kaydet
            if "_perf_metrics_cache" not in _GLOBAL_DATA_STORE:
                _GLOBAL_DATA_STORE["_perf_metrics_cache"] = {}
            _GLOBAL_DATA_STORE["_perf_metrics_cache"][cache_key] = (time.time(), result)
            
            return result
    except Exception as e:
        _append_log_txt(f"⚠️ Performance Metrics Error: {e}")
        return {}

def check_kill_switch(max_consecutive_loss: int = 5, min_expectancy: float = -1.0,
                      rolling_window: int = 20) -> dict:
    """Kill-switch koşullarını kontrol et"""
    metrics = calculate_performance_metrics(last_n=rolling_window)
    
    if not metrics or metrics.get('total_trades', 0) < 5:
        return {"should_stop": False, "reason": "Yeterli veri yok", "metrics": metrics}
    
    result = {
        "should_stop": False,
        "reason": None,
        "metrics": metrics
    }
    
    # Kontroller
    if metrics.get('max_consecutive_loss', 0) >= max_consecutive_loss:
        result["should_stop"] = True
        result["reason"] = f"🔴 Üst üste {metrics['max_consecutive_loss']} kayıp!"
    elif metrics.get('expectancy', 0) < min_expectancy:
        result["should_stop"] = True
        result["reason"] = f"🔴 Negatif expectancy: {metrics['expectancy']:.4f}"
    elif metrics.get('win_rate', 100) < 25 and metrics.get('total_trades', 0) >= 10:
        result["should_stop"] = True
        result["reason"] = f"🔴 Çok düşük WinRate: {metrics['win_rate']:.1f}%"
    
    return result


# ═══════════════════════════════════════════════════════════════════════
# ✅ v17: Kill-Switch Manager (Otomatik Koruma Sistemi)
# ═══════════════════════════════════════════════════════════════════════

class KillSwitchManager:
    """
    Kill-Switch yöneticisi - Kötü performansta otomatik koruma
    
    Özellikler:
    - Üst üste kayıp → Trade duraklatma
    - Negatif expectancy → Uyarı
    - Coin bazlı koruma → Kötü coin'i geçici durdur
    - Manuel kontrol → İstediğinde aç/kapat
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        # Config
        self.config = {
            "enabled": False,  # UI'dan açılacak
            "max_consecutive_loss": 5,
            "consecutive_loss_action": "PAUSE",  # PAUSE, WARN
            "pause_duration_minutes": 60,
            "coin_max_consecutive_loss": 3,
            "coin_pause_duration_minutes": 30,
            "min_expectancy": -2.0,
            "min_win_rate": 25.0,
        }
        
        # State
        self.is_paused = False
        self.pause_until = None
        self.pause_reason = None
        self.paused_coins = {}  # symbol -> pause_until
        self.total_pauses = 0
        self._last_pause_end = None  # ✅ v53.52: Pause sonrası cooldown için
        
        self._initialized = True
    
    def check_can_trade(self, symbol: str = None) -> dict:
        """Trade yapılabilir mi kontrol et"""
        if not self.config.get("enabled", False):
            return {"can_trade": True, "action": "DISABLED", "reason": "Kill-switch kapalı"}
        
        now = datetime.now()
        
        # Global pause kontrolü
        if self.is_paused:
            if self.pause_until and now >= self.pause_until:
                # Süre doldu - ✅ v53.52 FIX: Pause sonrası 5dk cooldown ekle
                self.is_paused = False
                self.pause_until = None
                self.pause_reason = None
                # ✅ v53.52: Pause sonrası yeni tetikleme için cooldown (sonsuz döngü fix)
                self._last_pause_end = now
                _append_log_txt("🛡️ KILL-SWITCH: ⏰ Pause süresi doldu, trading aktif (5dk cooldown)")
            else:
                remaining = (self.pause_until - now).total_seconds() / 60 if self.pause_until else 0
                return {
                    "can_trade": False,
                    "action": "PAUSED",
                    "reason": f"Trading duraklatıldı ({remaining:.0f} dk kaldı): {self.pause_reason}"
                }
        
        # Coin bazlı pause kontrolü
        if symbol and symbol in self.paused_coins:
            pause_until = self.paused_coins[symbol]
            if now >= pause_until:
                del self.paused_coins[symbol]
                _append_log_txt(f"🛡️ KILL-SWITCH: ⏰ {symbol} pause süresi doldu")
            else:
                remaining = (pause_until - now).total_seconds() / 60
                return {
                    "can_trade": False,
                    "action": "COIN_PAUSED",
                    "reason": f"{symbol} duraklatıldı ({remaining:.0f} dk kaldı)"
                }
        
        # ✅ v53.52 FIX: Pause sonrası 5dk cooldown - sonsuz döngü önleme
        # Pause bittikten sonra en az 5 dakika geçmeden yeni pause tetikleme
        if hasattr(self, '_last_pause_end') and self._last_pause_end:
            cooldown_minutes = 5
            elapsed = (now - self._last_pause_end).total_seconds() / 60
            if elapsed < cooldown_minutes:
                # Cooldown içindeyiz - yeni pause tetikleme, sadece izin ver
                return {"can_trade": True, "action": "POST_PAUSE_COOLDOWN", 
                        "reason": f"Pause sonrası cooldown ({cooldown_minutes - elapsed:.0f} dk kaldı)"}
        
        # Metrikler kontrolü
        metrics = calculate_performance_metrics(last_n=20)
        if metrics and metrics.get('total_trades', 0) >= 5:
            consec_loss = metrics.get('max_consecutive_loss', 0)
            
            # Global consecutive loss
            if consec_loss >= self.config["max_consecutive_loss"]:
                self._trigger_pause(
                    f"Üst üste {consec_loss} kayıp",
                    self.config["pause_duration_minutes"]
                )
                return {
                    "can_trade": False,
                    "action": "PAUSE_TRIGGERED",
                    "reason": f"Üst üste {consec_loss} kayıp - {self.config['pause_duration_minutes']} dk pause"
                }
        
        # Coin bazlı consecutive loss
        if symbol:
            coin_consec = get_consecutive_losses(symbol)
            if coin_consec >= self.config["coin_max_consecutive_loss"]:
                self._trigger_coin_pause(
                    symbol,
                    f"{coin_consec} üst üste kayıp",
                    self.config["coin_pause_duration_minutes"]
                )
                return {
                    "can_trade": False,
                    "action": "COIN_PAUSE_TRIGGERED",
                    "reason": f"{symbol}: {coin_consec} üst üste kayıp - {self.config['coin_pause_duration_minutes']} dk pause"
                }
        
        return {"can_trade": True, "action": "ALLOW", "reason": "OK"}
    
    def _trigger_pause(self, reason: str, duration_minutes: int):
        """Global pause tetikle"""
        # ✅ v53.52 FIX: Zaten pause aktifse tekrar tetikleme (sonsuz döngü önleme)
        if self.is_paused:
            return  # Zaten pause aktif, tekrar tetikleme
        
        self.is_paused = True
        self.pause_until = datetime.now() + timedelta(minutes=duration_minutes)
        self.pause_reason = reason
        self.total_pauses += 1
        _append_log_txt(f"🛡️ KILL-SWITCH: ⏸️ GLOBAL PAUSE ({duration_minutes} dk): {reason}")
        send_telegram(f"🛡️ KILL-SWITCH AKTİF\n⏸️ Trading {duration_minutes} dk duraklatıldı\n📋 Sebep: {reason}")
    
    def _trigger_coin_pause(self, symbol: str, reason: str, duration_minutes: int):
        """Coin bazlı pause tetikle"""
        self.paused_coins[symbol] = datetime.now() + timedelta(minutes=duration_minutes)
        _append_log_txt(f"🛡️ KILL-SWITCH: ⏸️ {symbol} PAUSE ({duration_minutes} dk): {reason}")
    
    def force_enable(self, symbol: str = None):
        """Manuel olarak aktif et"""
        if symbol:
            self.paused_coins.pop(symbol, None)
            _append_log_txt(f"🛡️ KILL-SWITCH: ✅ {symbol} manuel aktif edildi")
        else:
            self.is_paused = False
            self.pause_until = None
            self.pause_reason = None
            _append_log_txt("🛡️ KILL-SWITCH: ✅ Global pause manuel kaldırıldı")
    
    def get_status(self) -> dict:
        """Mevcut durumu döndür"""
        return {
            "enabled": self.config.get("enabled", False),
            "is_paused": self.is_paused,
            "pause_until": self.pause_until.isoformat() if self.pause_until else None,
            "pause_reason": self.pause_reason,
            "paused_coins": {k: v.isoformat() for k, v in self.paused_coins.items()},
            "total_pauses": self.total_pauses,
            "config": self.config
        }


def get_kill_switch_manager() -> KillSwitchManager:
    """Kill-Switch manager singleton'ı döndür"""
    return KillSwitchManager()


def db_load_positions_to_global():
    # ✅ DÜZELTME: Nested lock'ları önlemek için settings'i ÖNCE al
    with _global_settings_lock:
        bot_settings = _GLOBAL_DATA_STORE.get("settings", {})
        sl_tp_enabled = bot_settings.get("enable_sl_tp", False)
    
    with _global_positions_lock:
        _GLOBAL_DATA_STORE['positions'] = {}
        try:
            with get_db_conn() as conn: # YENİ GÜVENLİ YAPI
                c = conn.cursor()
                
                # --- DÜZELTME: Orijinal kod (v7'den) 'for' döngüsünün içine geri eklendi ---
                # DEĞİŞTİ: 'CLOSED' olmayan tüm pozisyonları yükle
                for row in c.execute("SELECT * FROM positions WHERE status NOT IN ('CLOSED', 'FAILED_CLOSE')"):
                    _GLOBAL_DATA_STORE['positions'][row['symbol']] = {
                        "side": row['side'],
                        "entry_price": D(str(row['entry_price'])),
                        "qty": D(str(row['qty'])),
                        "sl": D(str(row['sl_price'])),
                        "tp": D(str(row['tp_price'])),
                        "retry_count": row['retry_count'],
                        "status": row['status'] # YENİ: Durumu da yükle
                    }
                # --- DÜZELTME SONU ---
                
            _append_log_txt(f"DB: {len(_GLOBAL_DATA_STORE['positions'])} açık/bekleyen pozisyon global depoya yüklendi.")
            
            # 🆕 YENİ: Açık pozisyon varsa ve SL/TP aktifse monitor'u başlat
            # ✅ DÜZELTME: Lock dışında çağır (nested lock önleme)
            has_positions = bool(_GLOBAL_DATA_STORE['positions'])
            
        except Exception as e:
            _append_log_txt(f"HATA: Pozisyonlar DB'den yüklenemedi: {e}")
            has_positions = False
    
    # ✅ Lock DIŞINDA monitor başlat (deadlock önleme)
    # ✅ v16 FIX: Lazy call - fonksiyon henüz tanımlanmamış olabilir
    if has_positions and sl_tp_enabled:
        try:
            start_position_price_monitor()
            _append_log_txt("✅ Açık pozisyonlar tespit edildi, pozisyon monitörü başlatıldı")
        except NameError:
            # Fonksiyon henüz tanımlanmadı, main'de çağrılacak
            if random.randint(1, 100) == 1:
                _append_log_txt("⏳ start_position_price_monitor henüz tanımlanmadı, main'de çağrılacak")
def _db_save_position_sync(symbol: str, pos: dict):
    """
    SENKRON DB yazma - Kritik işlemler için
    
    WARNING: Bu fonksiyon blocking'dir! WebSocket thread'den direk çağırma!
    Sadece db_save_position(priority=True) veya kritik path'lerden çağrılmalı.
    """
    # ✅ v10.12 FIX: Silinmiş pozisyonları tekrar DB'ye yazma!
    with _deleted_positions_lock:
        if symbol in _DELETED_POSITIONS:
            _append_log_txt(f"🛡️ DB KORUMA: {symbol} silinmiş pozisyon, tekrar yazılmadı")
            return True  # Silently skip
    
    current_status = pos.get('status', 'OPEN')
    
    # ✅ v10.9 FIX: CLOSED pozisyonları tekrar OPEN yapma!
    # Race condition: Trailing monitor CLOSED pozisyonu güncelleyebilir
    if current_status in ['CLOSED', 'FAILED_CLOSE']:
        return True  # Silently skip - zaten kapalı
    
    # UPDATING durumlarında takılmasını önle
    if current_status in ['UPDATING_SL', 'UPDATING_TP']:
        retry_count = pos.get('retry_count', 0)
        if retry_count > 5:
            current_status = 'OPEN'
            pos['retry_count'] = 0
            _append_log_txt(f"⚠️ {symbol} UPDATING durumunda çok uzun kaldı, OPEN'a dönüldü")
    
    max_attempts = 5
    for attempt in range(max_attempts):
        try:
            with get_db_conn() as conn:
                conn.execute("BEGIN IMMEDIATE")
                c = conn.cursor()
                
                # ✅ v10.9 FIX: Önce DB'de CLOSED mı kontrol et
                c.execute("SELECT status FROM positions WHERE symbol=?", (symbol,))
                existing = c.fetchone()
                if existing and existing['status'] in ('CLOSED', 'FAILED_CLOSE'):
                    # DB'de zaten CLOSED, üzerine yazma!
                    return True
                
                c.execute("""
                    INSERT INTO positions (symbol, side, entry_price, qty, sl_price, tp_price, status, retry_count)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(symbol) DO UPDATE SET
                        side=excluded.side, entry_price=excluded.entry_price, qty=excluded.qty,
                        sl_price=excluded.sl_price, tp_price=excluded.tp_price, 
                        status=excluded.status,  
                        retry_count=excluded.retry_count
                """, (symbol, pos['side'], str(pos['entry_price']), str(pos['qty']), 
                      str(pos['sl']), str(pos['tp']), current_status, pos.get('retry_count', 0)))
                
                conn.commit()
                return True  # Başarılı
                
        except sqlite3.OperationalError as e:
            if "database is locked" in str(e) and attempt < max_attempts - 1:
                time.sleep(0.02 * (attempt + 1))  # 20ms, 40ms, 60ms, 80ms, 100ms
            else:
                _append_log_txt(f"❌ DB SYNC WRITE ERROR: {symbol} - {e} (Attempt {attempt+1})")
                return False
        except Exception as e:
            _append_log_txt(f"❌ DB SAVE ERROR: {symbol} - {e}")
            return False
    
    return False  # Max attempts exceeded

# ============================================================================
# 🔒 FIX #1: VERSIONED WRITES HELPER
# ============================================================================

def _stamp_position_timestamp(pos: dict) -> dict:
    """
    Add/update timestamp on position for optimistic locking.
    
    This prevents zombie data race where async queue overwrites
    newer sync writes.
    """
    pos['update_timestamp'] = time.time()
    return pos

def db_save_position(symbol: str, pos: dict, priority: bool = False):
    """
    Pozisyonu DB'ye kaydet - Async Queue veya Sync mode.
    
    Args:
        symbol: Sembol adı
        pos: Pozisyon dictionary'si
        priority: True ise SENKRON yaz (kritik işlemler için), False ise ASYNC queue'ya at
    
    ✅ FIX #1: Optimistic locking - positions are timestamped
    """
    
    # ✅ v10.12 FIX: Silinmiş pozisyonları DB'ye yazma!
    with _deleted_positions_lock:
        if symbol in _DELETED_POSITIONS:
            return  # Silently skip
    
    # ✅ FIX #1: Stamp with timestamp for versioned writes
    pos = _stamp_position_timestamp(pos)
    
    # KRİTİK İŞLEMLER için SENKRON yaz
    current_status = pos.get('status', 'OPEN')
    
    # ✅ FIX 3: HWM updates da kritik! Queue drop olursa trailing SL bozulur
    is_hwm_update = (current_status == 'UPDATING_SL' and 
                     pos.get('tp', 0) > pos.get('entry_price', 0))  # TP > entry = HWM artışı
    
    # ✅ FIX 1: Position OPEN da kritik! İlk açılışta async olursa SL check fail olabilir
    is_initial_open = (current_status == 'OPEN' and 
                       pos.get('entry_price') and 
                       not pos.get('retry_count', 0))  # İlk açılış
    
    if priority or current_status in ('CLOSED', 'CLOSING', 'FAILED_CLOSE') or is_hwm_update or is_initial_open:
        # ✅ SENKRON YAZIM - Kritik durumlarda hemen yaz, queue'ya gitme
        _db_save_position_sync(symbol, pos)
        return
    
    else:
        # ✅ ASYNC YAZIM - Trailing SL güncellemeleri için non-blocking
        try:
            _DB_WRITE_QUEUE.put((symbol, pos.copy(), priority), block=False)
        except QueueFull:
            # ✅ Queue dolu - sync fallback (doesn't block if queue is full because we write directly)
            _append_log_txt(f"⚠️ DB WRITE QUEUE FULL ({_DB_WRITE_QUEUE.qsize()}/2000)! Using sync fallback: {symbol}")
            # Use direct sync write - NOT recursive call to db_save_position()
            _db_save_position_sync(symbol, pos)
        except Exception as e:
            # Other errors - also use sync fallback
            _append_log_txt(f"⚠️ DB Write Queue ERROR! Using sync fallback: {symbol} - {e}")
            _db_save_position_sync(symbol, pos)
def db_close_position(symbol: str):
    """Pozisyonu DB'den ve RAM'den tamamen sil"""
    try:
        # ✅ v10.12 FIX: Önce DELETED set'e ekle (tüm yazma işlemlerini engelle)
        with _deleted_positions_lock:
            _DELETED_POSITIONS.add(symbol)
        
        # ✅ v10.12 FIX: RAM'den de sil (trailing monitor'ü engelle)
        with _global_positions_lock:
            _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
        
        # DB'den sil
        with get_db_conn() as conn:
            c = conn.cursor()
            c.execute("DELETE FROM positions WHERE symbol = ?", (symbol,))
            _append_log_txt(f"🗑️ DB: {symbol} pozisyonu silindi (RAM+DB)")
    except Exception as e:
        _append_log_txt(f"HATA: Pozisyon silinemedi: {e}")

def db_fetch_trade_logs(limit: int = 1000) -> pd.DataFrame:
    try:
        with get_db_conn() as conn: # YENİ GÜVENLİ YAPI
            df = pd.read_sql("SELECT * FROM trade_logs ORDER BY id DESC LIMIT ?", conn, params=(limit,))
        # conn.close() SİLİNDİ
            return df
    except Exception as e:
        _append_log_txt(f"HATA: Loglar DB'den okunamadı: {e}")
        return pd.DataFrame()

def db_clear_logs_and_positions():
    try:
        with get_db_conn() as conn: # YENİ GÜVENLİ YAPI
            c = conn.cursor()
            c.execute("DELETE FROM trade_logs")
            c.execute("DELETE FROM positions")
            # ✅ v84: SQLite lwm_tracking artık kullanılmıyor (RAM tabanlı)
            # Eski tablo varsa temizle (geriye uyumluluk)
            try:
                c.execute("DELETE FROM lwm_tracking")
            except:
                pass  # Tablo yoksa sorun değil
        # conn.commit() ve conn.close() SİLİNDİ
        
        # ✅ v84: RAM'deki LWM verilerini temizle
        global _LWM_RAM_TRACKING
        with _LWM_RAM_LOCK:
            _LWM_RAM_TRACKING.clear()
        
        # ✅ v76.1 FIX: RAM'deki LWM Manager'ı da temizle
        try:
            lwm_mgr = get_lwm_manager()
            if lwm_mgr and hasattr(lwm_mgr, '_tracking'):
                with lwm_mgr._lock:
                    lwm_mgr._tracking.clear()
                _append_log_txt("🧹 LWM: RAM temizlendi")
        except:
            pass
        
        _append_log_txt("DB: Loglar, Pozisyonlar ve LWM Takipleri temizlendi.")
    except Exception as e:
        _append_log_txt(f"HATA: DB temizlenemedi: {e}")

# ============================================================================
# 🔒 FIX #1: ENHANCED RAM/DB INITIALIZATION (ChatGPT + Gemini Combined)
# ============================================================================
# Problem: Streamlit refresh can make RAM appear empty
# Solution: Triple-layer protection
#   1. Process-level flag (survives refresh, resets on restart)
#   2. Session-level flag (tracks per-session load)
#   3. RAM empty check (final validation)

# DB başlatma - SADECE BİR KERE
_progress_bar.progress(45, text="Veritabanı başlatılıyor...")
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state["db_initialized"] = True

_progress_bar.progress(50, text="Pozisyonlar kontrol ediliyor...")

# ✅ CRITICAL: Process-level flag to detect true restarts
# This flag lives in process memory, NOT session state
# Streamlit refresh: flag stays True
# Process restart: flag resets to None
# Session state kullan, global değişken kullanma!
if "positions_loaded_from_db" not in st.session_state:
    st.session_state["positions_loaded_from_db"] = False

# ✅ Decision logic: Load from DB only when truly needed
should_load_from_db = False

# Check 1: Session state kontrolü
if not st.session_state.get("positions_loaded_from_db", False):
    should_load_from_db = True
    reason = "Initial load required"
    
# Check 2: RAM empty kontrolü KALDIRILDI - race condition yaratıyordu
# RAM boş olabilir çünkü tüm pozisyonlar kapatılmış olabilir
# Bu normal bir durum, DB'den tekrar yükleme gerektirmez
    
# Check 3: Session flag missing (edge case)
elif "positions_loaded_from_db" not in st.session_state:
    should_load_from_db = True
    reason = "Session flag missing"

# Execute load if needed
if should_load_from_db:
    # NOT: db_load_positions_to_global içinde zaten _global_positions_lock var
    # Dış lock kaldırıldı - nested lock deadlock riski taşıyordu
    _append_log_txt(f"🔄 LOADING FROM DB: {reason}")
    db_load_positions_to_global()
    
    # Set both flags
    #globals()["_PROCESS_POSITIONS_LOADED"] = True
    st.session_state["positions_loaded_from_db"] = True
    
    with _global_positions_lock:
        loaded_count = len(_GLOBAL_DATA_STORE.get("positions", {}))
    _append_log_txt(f"✅ Loaded {loaded_count} positions from DB")
else:
    # ✅ v31 FIX: Her 100 refresh'te bir log yaz
    with _global_settings_lock:
        skip_count = _GLOBAL_DATA_STORE.get("_skip_db_count", 0) + 1
        _GLOBAL_DATA_STORE["_skip_db_count"] = skip_count
        if skip_count % 100 == 1:  # İlk ve her 100'de bir
            _append_log_txt(f"ℹ️ SKIPPING DB LOAD: RAM is master (#{skip_count})")
    st.session_state["positions_loaded_from_db"] = True

# Pozisyon düzeltme thread'ini SADECE BİR KERE başlat
_progress_bar.progress(55, text="Thread'ler başlatılıyor...")
if "position_fix_thread_started" not in st.session_state:
    # ✅ v10.17 FIX: RAM'deki eski PENDING_BUY/RESERVING pozisyonlarını temizle
    # @st.cache_resource ile persist eden _GLOBAL_DATA_STORE'da takılı kalabilirler
    with _global_positions_lock:
        stale_symbols = []
        for symbol, pos in list(_GLOBAL_DATA_STORE.get("positions", {}).items()):
            if pos.get("status") == "RESERVING" or pos.get("side") == "PENDING_BUY":
                stale_symbols.append(symbol)
        
        for symbol in stale_symbols:
            _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
            _append_log_txt(f"🧹 STARTUP CLEANUP: {symbol} - Eski PENDING_BUY/RESERVING temizlendi")
    
    # İlk başlatmada takılı pozisyonları kontrol et
    _append_log_txt("STARTUP: Takılı pozisyonlar kontrol ediliyor...")
    if fix_stuck_positions():
        _append_log_txt("STARTUP: Takılı pozisyonlar düzeltildi!")
    
    # Thread'i başlat
    start_position_fix_thread()
    st.session_state["position_fix_thread_started"] = True


# --- v3/v3.1 Globals ---

if 'ws_connected' not in st.session_state: st.session_state['ws_connected'] = False
if 'ws_data' not in st.session_state: st.session_state['ws_data'] = {}
if 'ws_thread' not in st.session_state: st.session_state['ws_thread'] = None
if 'ws_app' not in st.session_state: st.session_state['ws_app'] = None
if 'last_scan_time' not in st.session_state: st.session_state['last_scan_time'] = 0
if 'last_scan_results' not in st.session_state: st.session_state['last_scan_results'] = []

for k,v in _INITIAL_CONFIG.items():
    if k not in st.session_state and k in ["api_key_input", "secret_input", "enable_telegram_checkbox", 
                                          "telegram_token_input", "telegram_chat_id_input", "webhook_url", 
                                          "trade_amount_type", "trade_amount_pct", "trade_amount_fixed", 
                                          "slip_block_thr_pct", "enable_sl_tp", "sl_tp_mode_radio", 
                                          "sl_pct", "tp_pct", "exchange", "watchlist", "use_ws",
                                          "enable_scanner", "scanner_quote", "scanner_top_n", "scanner_mode",
                                          "scanner_min_vol", "scanner_interval_min", "refresh_interval_sec",
                                          "use_ai", "ai_mode", "ai_train_mode", "ai_prob_thr", "ai_thr_mode", "ai_buy_thr", "ai_sell_thr", "ai_train_bars", "ai_intrabar"]:
        st.session_state[k] = v

# --------------- HTTP with retry ----------------
_session = None
_session_lock = threading.Lock()

def http() -> requests.Session:
    """
    Thread-safe HTTP session with connection pooling.
    ✅ v10.39 FIX: Connection pool limiti eklendi (socket exhaustion koruması)
    """
    global _session
    with _session_lock:
        if _session is None:
            s = requests.Session()
            retry = Retry(total=3, connect=3, read=3, backoff_factor=0.5,
                          status_forcelist=(429,500,502,503,504),
                          allowed_methods=frozenset(["GET","POST"]))
            # ✅ v10.39 FIX: Connection pool sınırlandırıldı
            # pool_connections: Farklı host'lara max bağlantı sayısı
            # pool_maxsize: Aynı host'a max bağlantı sayısı
            adapter = HTTPAdapter(
                max_retries=retry,
                pool_connections=10,  # Max 10 farklı host
                pool_maxsize=20       # Aynı host'a max 20 bağlantı
            )
            s.mount("https://", adapter)
            s.mount("http://", adapter)
            s.headers.update({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            })
            _session = s
        return _session

def _reset_http_session():
    """
    ✅ v10.39: Socket exhaustion durumunda session'ı sıfırla
    ✅ v9 FIX: Cooldown eklendi - çok sık sıfırlamayı önle
    """
    global _session, _last_session_reset
    with _session_lock:
        now = time.time()
        # ✅ v9: 60 saniye cooldown - çok sık sıfırlamayı önle
        if hasattr(_reset_http_session, '_last_reset'):
            if now - _reset_http_session._last_reset < 60:
                return  # Cooldown içinde, sıfırlama
        
        if _session is not None:
            try:
                _session.close()
            except:
                pass
            _session = None
            _reset_http_session._last_reset = now
            _append_log_txt("🔄 HTTP Session sıfırlandı (connection cleanup)")

# ✅ v10.39: Network Circuit Breaker - Çok fazla hata olursa istekleri durdur
_NETWORK_CIRCUIT_BREAKER = {
    "failures": 0,
    "last_failure": 0,
    "is_open": False,
    "open_until": 0
}
_CIRCUIT_BREAKER_LOCK = threading.Lock()
_CIRCUIT_BREAKER_THRESHOLD = 5   # ✅ v9 FIX: 10 → 5 (daha erken müdahale)
_CIRCUIT_BREAKER_COOLDOWN = 120  # ✅ v9 FIX: 30 → 120 saniye (socket'lerin temizlenmesi için)

def _check_circuit_breaker() -> bool:
    """
    Circuit breaker durumunu kontrol et.
    Returns: True = istek yapılabilir, False = bekle
    """
    with _CIRCUIT_BREAKER_LOCK:
        now = time.time()
        if _NETWORK_CIRCUIT_BREAKER["is_open"]:
            if now >= _NETWORK_CIRCUIT_BREAKER["open_until"]:
                # Cooldown bitti, tekrar dene
                _NETWORK_CIRCUIT_BREAKER["is_open"] = False
                _NETWORK_CIRCUIT_BREAKER["failures"] = 0
                _append_log_txt("🟢 Network Circuit Breaker KAPANDI - bağlantılar yeniden aktif")
                return True
            else:
                remaining = int(_NETWORK_CIRCUIT_BREAKER["open_until"] - now)
                # Sadece her 10 saniyede bir log yaz (spam önleme)
                if int(now) % 10 == 0:
                    _append_log_txt(f"⏳ Circuit Breaker AÇIK - {remaining}s kaldı")
                return False
        return True

def _record_network_failure():
    """Network hatası kaydet, gerekirse circuit breaker'ı aç"""
    with _CIRCUIT_BREAKER_LOCK:
        now = time.time()
        _NETWORK_CIRCUIT_BREAKER["failures"] += 1
        _NETWORK_CIRCUIT_BREAKER["last_failure"] = now
        
        if _NETWORK_CIRCUIT_BREAKER["failures"] >= _CIRCUIT_BREAKER_THRESHOLD:
            _NETWORK_CIRCUIT_BREAKER["is_open"] = True
            _NETWORK_CIRCUIT_BREAKER["open_until"] = now + _CIRCUIT_BREAKER_COOLDOWN
            _append_log_txt(f"🔴 Network Circuit Breaker AÇILDI! {_CIRCUIT_BREAKER_COOLDOWN}s bekleniyor...")
            # Session'ı da sıfırla
            _reset_http_session()

def _record_network_success():
    """Başarılı istek - hata sayacını sıfırla"""
    with _CIRCUIT_BREAKER_LOCK:
        _NETWORK_CIRCUIT_BREAKER["failures"] = 0

class RateLimiter:
    """API çağrılarını sınırlamak için basit bir thread-safe rate limiter."""
    def __init__(self, max_calls: int, period: float):
        self.max_calls = max_calls; self.period = period
        self.calls = deque(); self.lock = threading.Lock()
    
    def __call__(self, func):
        def wrapper(*args, **kwargs):
            with self.lock:
                now = time.time()
                while self.calls and self.calls[0] < now - self.period:
                    self.calls.popleft()
                
                if len(self.calls) >= self.max_calls:
                    sleep_time = (self.calls[0] + self.period) - now
                    if sleep_time > 0:
                        _append_log_txt(f"RATE LIMIT: {func.__name__} için {sleep_time:.2f}s bekleniyor...")
                        time.sleep(sleep_time)
                
                self.calls.append(time.time())
            return func(*args, **kwargs)
        return wrapper

binance_rate_limiter = RateLimiter(max_calls=10, period=1.0)  # 20'den 10'a düşür
_progress_bar.progress(60, text="HTTP ve Rate Limiter hazır...")


def _ping_ok(url: str) -> bool:
    try: return http().get(url + "/api/v3/ping", timeout=2).ok
    except Exception: return False

def resolve_base(exchange: str) -> str:
    key = f"_resolved_base_{exchange}"
    if key in st.session_state: return st.session_state[key]
    # ✅ Use centralized API_CONFIG instead of hardcoded URLs
    cand = get_api_url(exchange, "rest")
    alt = API_CONFIG["binance_com"]["rest_url"]
    base = cand if _ping_ok(cand) else alt
    st.session_state[key] = base
    if base == alt and exchange == "Binance TR":
        st.session_state["_fallback_notes"] = True
    return base

def base_url(exchange: str) -> str: return resolve_base(exchange)

# --- YENİ EKLENEN BLOK (DOĞRU YERE TAŞINDI VE TEMİZLENDİ) ---


# Güvenli marj ile saniyede 18 istek (Binance limiti 20 req/s)
binance_rate_limiter = RateLimiter(max_calls=18, period=1.0)
# --- TAŞINAN BLOĞUN SONU ---


def is_ts_error(resp: requests.Response) -> bool:
    """
    Timestamp hatası (-1021) olup olmadığını kontrol eder.
    (Bu fonksiyonun rate limit'e ihtiyacı yoktur ve mükerrer tanımı kaldırılmıştır.)
    """
    try:
        j = resp.json()
        if isinstance(j, dict) and j.get("code") == -1021: return True
    except Exception: pass
    return ("-1021" in (getattr(resp,"text","") or ""))


@binance_rate_limiter # <-- DOĞRU YER: Sunucu zamanı çekme API çağrısı
def _server_time_ms(exchange: str) -> int:
    """
    Sunucu zamanını çeker. (Mükerrer tanımı kaldırılmıştır.)
    """
    r = http().get(f"{base_url(exchange)}/api/v3/time", timeout=5)
    r.raise_for_status()
    return int(r.json()["serverTime"])


def _sync_time(exchange: str, force: bool=False) -> None:
    key = f"_time_offset_ms_{exchange}"; lk  = f"_time_sync_last_{exchange}"; now = time.time()
    if force or (key not in st.session_state) or (now - st.session_state.get(lk,0)) > 300:
        try:
            server = _server_time_ms(exchange); local  = int(time.time()*1000)
            st.session_state[key] = server - local; st.session_state[lk]  = now
        except Exception:
            st.session_state[key] = 0; st.session_state[lk]  = now

def ts_ms(exchange: str) -> int:
    _sync_time(exchange)
    return int(time.time()*1000) + int(st.session_state.get(f"_time_offset_ms_{exchange}",0))
# ---------------- ZigZag + helpers ----------------
def ema(s: pd.Series, length: int) -> pd.Series:
    return s.ewm(span=length, adjust=False, min_periods=length).mean()
def get_interval_seconds(interval_str: str) -> int:
    """Seçili bar aralığını saniyeye çevirir."""
    if interval_str.endswith("m"):
        return int(interval_str[:-1]) * 60
    elif interval_str.endswith("h"):
        return int(interval_str[:-1]) * 3600
    elif interval_str.endswith("d"):
        return int(interval_str[:-1]) * 86400
    elif interval_str.endswith("w"):
        return int(interval_str[:-1]) * 604800
    return 900 # Varsayılan 15dk
def zigzag_signals(df: pd.DataFrame, depth:int=30, deviation_pct:float=3.0, backstep:int=5, *,
                   instant_confirm: bool = False) -> pd.DataFrame:
    out = df.copy(); n = len(out)
    if n<2:
        out["pivot_type"]=np.nan; out["pivot_price"]=np.nan; out["Buy"]=False; out["Sell"]=False; return out
    high=out["high"].to_numpy(float); low=out["low"].to_numpy(float); close=out["close"].to_numpy(float)
    pct=deviation_pct/100.0; dir_up = close[1]>=close[0]
    cur_ext_idx=0; cur_ext_price = high[0] if dir_up else low[0]
    pivot_type = np.zeros(n, dtype=int); pivot_price = np.full(n, np.nan)
    last_pivot_idx=0; last_pivot_price=cur_ext_price; last_pivot_type=+1 if dir_up else -1
    bars_since_ext=0
    wait_thresh = 0 if instant_confirm else max(1, min(backstep, (depth//6) or 1))
    for i in range(1,n):
        bars_since_ext+=1
        if dir_up:
            if high[i]>cur_ext_price: cur_ext_price=high[i]; cur_ext_idx=i; bars_since_ext=0
            down=(cur_ext_price-low[i])/max(cur_ext_price,1e-12)
            if down>=pct and bars_since_ext>=wait_thresh:
                stamp_idx = cur_ext_idx
                pivot_type[stamp_idx]=+1; pivot_price[stamp_idx]=cur_ext_price
                last_pivot_idx, last_pivot_price, last_pivot_type = stamp_idx, cur_ext_price, +1
                dir_up=False; cur_ext_idx=i; cur_ext_price=low[i]; bars_since_ext=0
        else:
            if low[i]<cur_ext_price: cur_ext_price=low[i]; cur_ext_idx=i; bars_since_ext=0
            up=(high[i]-cur_ext_price)/max(cur_ext_price,1e-12)
            if up>=pct and bars_since_ext>=wait_thresh:
                stamp_idx = cur_ext_idx
                pivot_type[stamp_idx]=-1; pivot_price[stamp_idx]=cur_ext_price
                last_pivot_idx, last_pivot_price, last_pivot_type = stamp_idx, cur_ext_price, -1
                dir_up=True; cur_ext_idx=i; cur_ext_price=high[i]; bars_since_ext=0
        if last_pivot_type==+1 and (i-last_pivot_idx)<=backstep and high[i]>last_pivot_price:
            last_pivot_price=high[i]; pivot_price[last_pivot_idx]=last_pivot_price
        elif last_pivot_type==-1 and (i-last_pivot_idx)<=backstep and low[i]<last_pivot_price:
            last_pivot_price=low[i]; pivot_price[last_pivot_idx]=last_pivot_price
    out["pivot_type"]=pivot_type.astype(float); out["pivot_price"]=pivot_price
    pt=out["pivot_type"]
    out["Buy"]=(pt==-1)&(pd.Series(pt).shift(1)!=-1); out["Sell"]=(pt==+1)&(pd.Series(pt).shift(1)!=+1)
    return out



# ... (kodun üst kısmı) ...



# ✅ v10.34: Thread-safe global cache fonksiyonları
# Thread'ler st.session_state'e erişemiyor, bu yüzden global dict kullanıyoruz
# Cache'ler dosyanın başında tanımlandı: _KLINE_CACHE, _AI_PREDICTION_CACHE, _TOP_MOVERS_CACHE

# Cache MAX_AGE - makul süreler
_KLINE_CACHE_MAX_AGE = 120   # 2 dakika
_AI_PREDICTION_CACHE_MAX_AGE = 60  # 1 dakika

def _cleanup_old_cache_entries():
    """Eski cache entry'lerini temizle - her refresh'te çağrılır"""
    now = time.time()
    
    # Kline cache temizliği (MAX_AGE kontrolü)
    with _KLINE_CACHE_LOCK:
        keys_to_remove = []
        for key, cache_time in list(_KLINE_CACHE["time"].items()):
            if now - cache_time > _KLINE_CACHE_MAX_AGE:
                keys_to_remove.append(key)
        for key in keys_to_remove:
            _KLINE_CACHE["data"].pop(key, None)
            _KLINE_CACHE["time"].pop(key, None)
        if keys_to_remove:
            _append_log_txt(f"🧹 CACHE CLEANUP: {len(keys_to_remove)} kline entry temizlendi")
    
    # AI prediction cache temizliği
    with _AI_PREDICTION_CACHE_LOCK:
        keys_to_remove = []
        for key, cache_time in list(_AI_PREDICTION_CACHE["time"].items()):
            if now - cache_time > _AI_PREDICTION_CACHE_MAX_AGE:
                keys_to_remove.append(key)
        for key in keys_to_remove:
            _AI_PREDICTION_CACHE["data"].pop(key, None)
            _AI_PREDICTION_CACHE["time"].pop(key, None)
        if keys_to_remove:
            _append_log_txt(f"🧹 CACHE CLEANUP: {len(keys_to_remove)} AI prediction entry temizlendi")
    
    # ✅ v12.1: MTF cache temizliği
    with _MTF_CACHE_LOCK:
        keys_to_remove = []
        for key, cache_time in list(_MTF_CACHE["time"].items()):
            if now - cache_time > _MTF_CACHE_TTL * 2:  # 2x TTL sonra temizle
                keys_to_remove.append(key)
        for key in keys_to_remove:
            _MTF_CACHE["data"].pop(key, None)
            _MTF_CACHE["time"].pop(key, None)
        # Spam önlemek için log yazmıyoruz (MTF cache küçük kalır)

# Bar aralığını saniyeye çevir
_INTERVAL_TO_SECONDS = {
    "1m": 60, "3m": 180, "5m": 300, "15m": 900,
    "30m": 1800, "1h": 3600, "4h": 14400, "1d": 86400,
}

# Intrabar ON için kısa ama makul TTL
# ✅ v9 FIX: Socket exhaustion önleme - TTL artırıldı
_KLINE_TTL_INTRABAR = {
    "1m": 30, "3m": 45, "5m": 60, "15m": 90,
    "30m": 120, "1h": 180, "4h": 300, "1d": 600,
}

def _get_ai_prediction_ttl(interval: str, intrabar: bool) -> int:
    """AI prediction cache TTL hesapla"""
    if intrabar:
        # ✅ v9 FIX: Socket exhaustion önleme - TTL artırıldı
        # 30sn = UI refresh (10sn) × 3 (biraz marj)
        return 30
    else:
        # Intrabar OFF: Uzun TTL - kapanmış bar değişmiyor
        bar_seconds = _INTERVAL_TO_SECONDS.get(interval, 300)
        return int(bar_seconds * 0.8)  # Bar kapanmadan önce yenile

def _get_kline_ttl(interval: str, intrabar: bool) -> int:
    """Bar aralığı ve Intrabar ayarına göre TTL hesapla"""
    if intrabar:
        # Intrabar ON: Kısa TTL - canlı veri lazım
        return _KLINE_TTL_INTRABAR.get(interval, 60)
    else:
        # Intrabar OFF: Uzun TTL - kapanmış bar yeterli
        # TTL = bar_aralığı * 0.9 (bar kapanmadan biraz önce yenile)
        bar_seconds = _INTERVAL_TO_SECONDS.get(interval, 300)
        return int(bar_seconds * 0.9)

@binance_rate_limiter
def fetch_klines(exchange: str, symbol: str, interval: str, limit: int, intrabar: bool = None) -> Optional[pd.DataFrame]:
    """Kline verisi çeker - bar aralığı ve Intrabar ayarına göre dinamik TTL cache"""
    
    # ✅ v10.39: Circuit breaker kontrolü
    if not _check_circuit_breaker():
        return None  # Network sorunlu, istek yapma
    
    # ✅ v10.18 FIX: intrabar parametresi varsa onu kullan, yoksa session_state'ten oku
    # (Thread içinden çağrıldığında session_state erişilemez)
    if intrabar is None:
        try:
            intrabar = st.session_state.get("ai_intrabar", False)
        except:
            intrabar = False
    
    # ✅ v10.34: Thread-safe global cache kullan
    cache_key = f"{exchange}_{symbol}_{interval}_{limit}_{intrabar}"
    ttl = _get_kline_ttl(interval, intrabar)
    now = time.time()
    
    # Cache kontrolü (thread-safe)
    with _KLINE_CACHE_LOCK:
        if cache_key in _KLINE_CACHE["data"]:
            cache_time = _KLINE_CACHE["time"].get(cache_key, 0)
            if now - cache_time < ttl:
                return _KLINE_CACHE["data"][cache_key]
    
    # Cache miss - API'den çek
    try:
        time.sleep(0.05)  # ✅ v40.4 PERF: 0.3 → 0.05 (rate limiter zaten var)
        
        r = http().get(f"{base_url(exchange)}/api/v3/klines",
                       params={"symbol":symbol.upper(),"interval":interval,"limit":int(limit)}, timeout=10)
        r.raise_for_status()
        raw = r.json()
        
        # ✅ v10.39: Başarılı istek - hata sayacını sıfırla
        _record_network_success()
        
        if not raw:
            _append_log_txt(f"API uyarısı: {symbol} için boş kline verisi alındı.")
            return None
        
        cols=["open_time","open","high","low","close","volume","close_time","qav","ntr","tb","tq","ig"]
        df=pd.DataFrame(raw, columns=cols)
        
        for c in ["open","high","low","close","volume"]: 
            df[c]=df[c].astype(float)
        
        df["open_time"]=pd.to_datetime(df["open_time"], unit="ms", utc=True)
        df["close_time"]=pd.to_datetime(df["close_time"],unit="ms", utc=True)
        df.set_index("close_time", inplace=True)
        df.index.name="time"
        
        result = df[["open","high","low","close","volume","open_time"]]
        
        # ✅ v10.34: Thread-safe global cache'e kaydet
        with _KLINE_CACHE_LOCK:
            _KLINE_CACHE["data"][cache_key] = result
            _KLINE_CACHE["time"][cache_key] = now
        
        return result
        
    except requests.exceptions.HTTPError as e:
        _append_log_txt(f"[WARN] Network HTTP Hatası ({symbol}): {type(e).__name__} - {e.response.status_code}")
        _record_network_failure()  # ✅ v10.39
    except requests.exceptions.ConnectionError as e:
        error_msg = str(e)
        _append_log_txt(f"[WARN] Network Bağlantı Hatası ({symbol}): {type(e).__name__} - {e}")
        _record_network_failure()  # ✅ v10.39
        # ✅ v10.39 FIX: Socket exhaustion (WinError 10055) durumunda session sıfırla
        if "10055" in error_msg or "arabellek" in error_msg.lower() or "buffer space" in error_msg.lower() or "10048" in error_msg:
            _append_log_txt(f"🚨 SOCKET EXHAUSTION TESPİT EDİLDİ! HTTP session sıfırlanıyor...")
            _reset_http_session()
            time.sleep(10)  # ✅ v9 FIX: 2sn → 10sn (socket'lerin temizlenmesi için)
    except requests.exceptions.Timeout as e:
        _append_log_txt(f"[WARN] Network Timeout ({symbol}): {type(e).__name__} - {e}")
        _record_network_failure()  # ✅ v10.39
    except requests.exceptions.RequestException as e:
        _append_log_txt(f"[WARN] Network Hatası ({symbol}): {type(e).__name__} - {e}")
        _record_network_failure()  # ✅ v10.39
    except (ValueError, KeyError) as e:
        _append_log_txt(f"[WARN] Data Parse Hatası ({symbol}): {type(e).__name__} - {e}")
    except Exception as e:
        _append_log_txt(f"[ERROR] Beklenmeyen Kline Hatası ({symbol}): {type(e).__name__} - {e}")
    
    return None

# ============================================================================
# ✅ v10.15: PARALLEL KLINE FETCH - UI donmasını önler
# ============================================================================
def fetch_klines_parallel(exchange: str, symbols: list, interval: str, limit: int, intrabar: bool = False) -> dict:
    """
    Birden fazla sembol için paralel kline çekimi.
    Sıralı: 8 saniye → Paralel: ~1-2 saniye
    
    Args:
        intrabar: Cache TTL'ini belirler (ON=kısa, OFF=uzun)
    """
    results = {}
    
    if not symbols:
        return results
    
    # ThreadPoolExecutor ile paralel fetch
    # ✅ v51 HIZ OPT: max_workers=5 (daha hızlı fetch, 20 sembole kadar optimal)
    max_workers = min(5, len(symbols))  # Sembol sayısından fazla worker açma
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Her sembol için bir future oluştur
        # ✅ v10.18 FIX: intrabar parametresini geç (thread içinde session_state erişilemez)
        future_to_symbol = {
            executor.submit(fetch_klines, exchange, sym, interval, limit, intrabar): sym 
            for sym in symbols
        }
        
        # Tamamlanan future'ları topla
        for future in as_completed(future_to_symbol):
            sym = future_to_symbol[future]
            try:
                results[sym] = future.result()
            except Exception as e:
                _append_log_txt(f"⚠️ Parallel fetch hatası ({sym}): {e}")
                results[sym] = None
    
    return results

# ============================================================================
# ✅ v12.1: MTF (Multi-Timeframe) TREND FİLTRESİ
# ============================================================================
# Küçük zaman dilimindeki sinyaller, büyük zaman dilimi trendi ile uyumlu olmalı
# "Küçük dalgalar (5m), büyük akıntıya (1h/4h) karşı gelemez"
# Kurumsal standart: EMA 200 - Fiyat > EMA200 = BULL, Fiyat < EMA200 = BEAR
# MTF Cache değişkenleri dosyanın başında tanımlı (satır ~425)

def get_mtf_timeframe(interval: str) -> str:
    """
    Alt zaman diliminden üst zaman dilimini belirle.
    
    Eşleştirme Tablosu (Endüstri Standardı):
    - 1m, 5m → 1h (1 saatlik trend)
    - 15m → 4h (4 saatlik trend)
    - 1h → 1d (günlük trend)
    - 4h → 1w (haftalık trend)
    """
    mapping = {
        "1m": "1h",
        "5m": "1h",
        "15m": "4h",
        "1h": "1d",
        "4h": "1w",
    }
    return mapping.get(interval, "4h")  # Varsayılan 4h

def get_mtf_trend(symbol: str, mtf_interval: str, ema_period: int = 200, exchange: str = "binance") -> dict:
    """
    Üst zaman dilimi trend bilgisini hesapla.
    
    Kurumsal Standart: EMA 200
    - Fiyat > EMA 200 = BULL (Alıcılar güçlü)
    - Fiyat < EMA 200 = BEAR (Satıcılar güçlü)
    
    Args:
        symbol: Sembol (örn: BTCUSDT)
        mtf_interval: Üst zaman dilimi (örn: 4h)
        ema_period: EMA periyodu (varsayılan 200 - kurumsal standart)
        exchange: Borsa (varsayılan "binance")
    
    Returns:
        {
            "trend": "BULL" | "BEAR",
            "price": float,  # Son kapanış
            "ema": float,    # EMA değeri
            "distance_pct": float,  # Fiyatın EMA'ya uzaklığı (%)
        }
    """
    cache_key = f"mtf_{symbol}_{mtf_interval}_{ema_period}_{exchange}"
    now = time.time()
    
    # Cache kontrolü
    with _MTF_CACHE_LOCK:
        if cache_key in _MTF_CACHE["data"]:
            cache_time = _MTF_CACHE["time"].get(cache_key, 0)
            if now - cache_time < _MTF_CACHE_TTL:
                return _MTF_CACHE["data"][cache_key]
    
    # Veri çek (EMA 200 hesabı için 205 bar yeterli)
    try:
        limit = ema_period + 5
        df = fetch_klines(exchange, symbol, mtf_interval, limit=limit, intrabar=False)
        
        if df is None or len(df) < ema_period:
            _append_log_txt(f"⚠️ MTF: {symbol} için yeterli {mtf_interval} verisi yok ({len(df) if df is not None else 0}/{ema_period})")
            return {"trend": "BULL", "price": 0, "ema": 0, "distance_pct": 0}  # Varsayılan BULL (işleme izin ver)
        
        # EMA hesapla
        close = df["close"]
        ema = close.ewm(span=ema_period, adjust=False).mean()
        
        last_price = close.iloc[-1]
        last_ema = ema.iloc[-1]
        
        # Fiyatın EMA'ya uzaklığı (%)
        distance_pct = ((last_price - last_ema) / last_ema) * 100 if last_ema > 0 else 0
        
        # Trend belirleme - Direkt karşılaştırma (Kurumsal Standart)
        # Fiyat > EMA = BULL, Fiyat < EMA = BEAR (buffer yok)
        if last_price > last_ema:
            trend = "BULL"
        else:
            trend = "BEAR"
        
        result = {
            "trend": trend,
            "price": last_price,
            "ema": last_ema,
            "distance_pct": round(distance_pct, 2)
        }
        
        # Cache'e kaydet
        with _MTF_CACHE_LOCK:
            _MTF_CACHE["data"][cache_key] = result
            _MTF_CACHE["time"][cache_key] = now
        
        return result
        
    except Exception as e:
        _append_log_txt(f"⚠️ MTF Trend Hatası ({symbol}): {e}")
        return {"trend": "BULL", "price": 0, "ema": 0, "distance_pct": 0}  # Hata durumunda işleme izin ver

def check_mtf_filter(symbol: str, signal: str, current_interval: str, ema_period: int = 200, exchange: str = "binance") -> Tuple[bool, str]:
    """
    MTF Filtresi: Sinyal üst zaman dilimi trendi ile uyumlu mu?
    
    Karar Mantığı:
    - BUY sinyali + Üst trend BULL → ONAY ✅
    - BUY sinyali + Üst trend BEAR → İPTAL ❌
    - SELL sinyali + Üst trend BEAR → ONAY ✅
    - SELL sinyali + Üst trend BULL → İPTAL ❌
    
    Args:
        symbol: Sembol
        signal: "BUY" veya "SELL"
        current_interval: Mevcut bar aralığı (örn: 5m)
        ema_period: EMA periyodu (varsayılan 200)
        exchange: Borsa (varsayılan "binance")
    
    Returns:
        (approved: bool, reason: str)
    """
    # Üst zaman dilimini belirle
    mtf_interval = get_mtf_timeframe(current_interval)
    
    # Trend bilgisini al
    mtf_data = get_mtf_trend(symbol, mtf_interval, ema_period, exchange)
    trend = mtf_data["trend"]
    price = mtf_data["price"]
    ema = mtf_data["ema"]
    distance = mtf_data["distance_pct"]
    
    # Filtre mantığı (Kurumsal Standart)
    if signal == "BUY":
        if trend == "BULL":
            return True, f"✅ MTF ONAY: {symbol} {mtf_interval} BULL (Fiyat {price:.4f} > EMA{ema_period} {ema:.4f}, {distance:+.1f}%)"
        else:
            return False, f"⛔ MTF FİLTRE: {symbol} {current_interval} AL veriyor ama {mtf_interval} Trendi DÜŞÜŞ (Fiyat {price:.4f} < EMA{ema_period} {ema:.4f}). İşlem İptal."
    
    elif signal == "SELL":
        # SELL sinyalleri genellikle pozisyon kapatmak için
        # Short desteği olmadığından SELL filtrelemesi opsiyonel
        if trend == "BEAR":
            return True, f"✅ MTF ONAY: {symbol} {mtf_interval} BEAR (Fiyat {price:.4f} < EMA{ema_period} {ema:.4f}, {distance:+.1f}%)"
        else:
            # SELL sinyalini BULL trendde de geçir (pozisyon kapatma için)
            # Eğer short desteği eklenirse bu değiştirilebilir
            return True, f"⚠️ MTF: {symbol} {mtf_interval} BULL ama SELL sinyali geçiriliyor (pozisyon kapatma)"
    
    return True, "MTF: Bilinmeyen sinyal tipi"

@binance_rate_limiter
def fetch_last_price(exchange: str, symbol: str) -> Optional[float]:
    try:
        r=http().get(f"{base_url(exchange)}/api/v3/ticker/price", params={"symbol":symbol.upper()}, timeout=5)
        r.raise_for_status(); return float(r.json()["price"])
    except requests.exceptions.RequestException as e:
        _append_log_txt(f"[WARN] Network Hatası (REST - {symbol}): {type(e).__name__} - {e}")
    except (ValueError, KeyError) as e:
        _append_log_txt(f"[WARN] Price Parse Hatası ({symbol}): {type(e).__name__} - {e}")
    except Exception as e:
        _append_log_txt(f"[ERROR] Son Fiyat Beklenmeyen Hata ({symbol}): {type(e).__name__} - {e}")
    return None

# ✅ v10.37: Aktif sembolleri çek/cache'den al (global fonksiyon)
def _get_active_symbols(exchange: str) -> set:
    """TRADING durumundaki sembolleri döndür (cache'li - 1 saat TTL)"""
    now = time.time()
    
    with _ACTIVE_SYMBOLS_CACHE_LOCK:
        # Cache geçerli mi?
        if _ACTIVE_SYMBOLS_CACHE["symbols"] and (now - _ACTIVE_SYMBOLS_CACHE["timestamp"] < _ACTIVE_SYMBOLS_TTL):
            return _ACTIVE_SYMBOLS_CACHE["symbols"]
    
    # Cache miss - API'den çek
    try:
        r = http().get(f"{base_url(exchange)}/api/v3/exchangeInfo", timeout=15)
        r.raise_for_status()
        data = r.json()
        
        active = set()
        for s in data.get("symbols", []):
            # TRADING durumunda ve SPOT işleme açık olanlar
            if s.get("status") == "TRADING" and s.get("isSpotTradingAllowed", False):
                active.add(s["symbol"])
        
        # Cache'e kaydet
        with _ACTIVE_SYMBOLS_CACHE_LOCK:
            _ACTIVE_SYMBOLS_CACHE["symbols"] = active
            _ACTIVE_SYMBOLS_CACHE["timestamp"] = now
        
        _append_log_txt(f"TARAYICI: {len(active)} aktif sembol cache'lendi (exchangeInfo)")
        return active
        
    except Exception as e:
        _append_log_txt(f"⚠️ TARAYICI: exchangeInfo çekilemedi: {e}")
        # Hata durumunda eski cache'i kullan veya boş döndür
        with _ACTIVE_SYMBOLS_CACHE_LOCK:
            return _ACTIVE_SYMBOLS_CACHE["symbols"] if _ACTIVE_SYMBOLS_CACHE["symbols"] else set()

@binance_rate_limiter
def fetch_top_movers(exchange: str, quote_asset: str, top_n: int, min_volume: float, scan_mode: str = "Dengeli") -> Optional[list]:
    """
    Gelişmiş sembol tarama - 3 mod:
    - "En Çok Yükselenler": Sadece 24h % değişime göre (eski davranış)
    - "Volatil + Likit": Yüksek volatilite + yüksek likidite
    - "Dengeli": Volatilite, momentum ve likidite dengesi (önerilen)
    
    TTL: Scanner interval'ın yarısı (her taramada taze veri garantisi)
    
    ✅ v10.37: Delist edilmiş sembolleri filtreler (status != TRADING)
    ✅ v44: Çift çağrı önleme
    """
    # ✅ v44: Çift çağrı önleme - global lock
    if not hasattr(fetch_top_movers, '_lock'):
        fetch_top_movers._lock = threading.Lock()
    
    if not fetch_top_movers._lock.acquire(blocking=False):
        # Başka bir çağrı zaten çalışıyor, cache'den dön
        with _TOP_MOVERS_CACHE_LOCK:
            cache_key = f"{exchange}_{quote_asset}_{top_n}_{min_volume}_{scan_mode}"
            if cache_key in _TOP_MOVERS_CACHE["data"]:
                return _TOP_MOVERS_CACHE["data"][cache_key]
        return None
    
    try:
        # ✅ v10.34: TTL hesapla
        try:
            scanner_interval_min = st.session_state.get("scanner_interval_min", 30)
            ttl = max(60, int(scanner_interval_min * 60 * 0.5))  # Minimum 1 dk, interval'ın yarısı
        except:
            ttl = 300  # Fallback: 5 dk
        
        cache_key = f"{exchange}_{quote_asset}_{top_n}_{min_volume}_{scan_mode}"
        now = time.time()
        
        # ✅ v10.34: Thread-safe global cache kontrolü
        with _TOP_MOVERS_CACHE_LOCK:
            if cache_key in _TOP_MOVERS_CACHE["data"]:
                cache_time = _TOP_MOVERS_CACHE["time"].get(cache_key, 0)
                if now - cache_time < ttl:
                    return _TOP_MOVERS_CACHE["data"][cache_key]
        
        _append_log_txt(f"TARAYICI: Top movers ({quote_asset}, mod={scan_mode}, istenen={top_n}) için API verisi çekiliyor...")
        r = http().get(f"{base_url(exchange)}/api/v3/ticker/24hr", timeout=15); r.raise_for_status()
        data = r.json(); df = pd.DataFrame(data)
        if df.empty:
            _append_log_txt("[WARN] TARAYICI: 24hr ticker verisi boş geldi."); return None
        
        # Gerekli kolonları al
        df = df[["symbol", "priceChangePercent", "quoteVolume", "highPrice", "lowPrice", "lastPrice", "count"]]
        for col in ["priceChangePercent", "quoteVolume", "highPrice", "lowPrice", "lastPrice", "count"]:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        df = df.dropna()
        
        # Quote asset filtresi
        df_filtered = df[df["symbol"].str.endswith(quote_asset.upper())].copy()
        
        # Stablecoin ve leveraged token'ları çıkar
        exclude_patterns = ['UPUSDT', 'DOWNUSDT', 'BULLUSDT', 'BEARUSDT', 
                          'USDCUSDT', 'BUSDUSDT', 'TUSDUSDT', 'USDPUSDT', 'FDUSDUSDT',
                          'EURUSDT', 'GBPUSDT', 'TRYUSDT', 'BRLUSDT']
        for pat in exclude_patterns:
            df_filtered = df_filtered[~df_filtered["symbol"].str.contains(pat, case=False)]
        
        # Minimum hacim filtresi
        df_filtered = df_filtered[df_filtered["quoteVolume"] >= min_volume]
        
        # Minimum işlem sayısı (likidite göstergesi)
        df_filtered = df_filtered[df_filtered["count"] >= 1000]  # En az 1000 işlem
        
        # ✅ v10.37: DELIST EDİLMİŞ SEMBOLLERİ FİLTRELE
        # exchangeInfo'dan status="TRADING" ve isSpotTradingAllowed=True olanları al
        active_symbols = _get_active_symbols(exchange)
        if active_symbols:
            before_count = len(df_filtered)
            df_filtered = df_filtered[df_filtered["symbol"].isin(active_symbols)]
            filtered_count = before_count - len(df_filtered)
            if filtered_count > 0:
                _append_log_txt(f"⚠️ TARAYICI: {filtered_count} delist/kapalı sembol filtrelendi")
        
        if df_filtered.empty:
            _append_log_txt(f"[WARN] TARAYICI: {quote_asset} filtresiyle sembol bulunamadı."); return None
        
        # Skorları hesapla
        # 1. Volatilite skoru: (high - low) / last * 100
        df_filtered["volatility"] = ((df_filtered["highPrice"] - df_filtered["lowPrice"]) / df_filtered["lastPrice"]) * 100
        
        # 2. Momentum skoru: priceChangePercent (pozitif = yukarı trend)
        df_filtered["momentum"] = df_filtered["priceChangePercent"]
        
        # 3. Likidite skoru: log(quoteVolume * count) - normalize için log
        df_filtered["liquidity"] = np.log10(df_filtered["quoteVolume"] * df_filtered["count"] + 1)
        
        # Skorları normalize et (0-1 arasına)
        for col in ["volatility", "momentum", "liquidity"]:
            col_min, col_max = df_filtered[col].min(), df_filtered[col].max()
            if col_max > col_min:
                df_filtered[f"{col}_norm"] = (df_filtered[col] - col_min) / (col_max - col_min)
            else:
                df_filtered[f"{col}_norm"] = 0.5
        
        # Tarama moduna göre skor hesapla
        if scan_mode == "En Çok Yükselenler":
            # Sadece momentum (eski davranış)
            df_filtered["final_score"] = df_filtered["momentum_norm"]
        elif scan_mode == "Volatil + Likit":
            # Volatilite %60 + Likidite %40
            df_filtered["final_score"] = (df_filtered["volatility_norm"] * 0.6 + 
                                          df_filtered["liquidity_norm"] * 0.4)
        else:  # "Dengeli" (varsayılan)
            # Volatilite %35 + Momentum %35 + Likidite %30
            df_filtered["final_score"] = (df_filtered["volatility_norm"] * 0.35 + 
                                          df_filtered["momentum_norm"] * 0.35 + 
                                          df_filtered["liquidity_norm"] * 0.30)
        
        # Aşırı düşüş yapanları çıkar (pump & dump riski)
        df_filtered = df_filtered[df_filtered["priceChangePercent"] > -15]
        
        # Sırala ve seç
        df_sorted = df_filtered.sort_values(by="final_score", ascending=False)
        
        # ✅ v10.18: Kaç sembol kriterlere uydu?
        available_count = len(df_sorted)
        actual_count = min(top_n, available_count)
        if available_count < top_n:
            _append_log_txt(f"⚠️ TARAYICI: {top_n} sembol istendi ama sadece {available_count} sembol kriterlere uyuyor (min_vol, vs.)")
        
        top_symbols = df_sorted.head(top_n)["symbol"].tolist()
        
        if not top_symbols:
            _append_log_txt(f"[WARN] TARAYICI: {quote_asset} için sembol bulunamadı (sıralama sonrası)."); return None
        
        # Detaylı log
        top_df = df_sorted.head(top_n)[["symbol", "priceChangePercent", "volatility", "quoteVolume", "final_score"]]
        for _, row in top_df.iterrows():
            _append_log_txt(f"  📊 {row['symbol']}: %{row['priceChangePercent']:.1f} | Vol:{row['volatility']:.1f}% | Skor:{row['final_score']:.2f}")
        
        _append_log_txt(f"TARAYICI ({scan_mode}): {top_symbols}")
        
        # ✅ v10.34: Thread-safe global cache'e kaydet
        with _TOP_MOVERS_CACHE_LOCK:
            _TOP_MOVERS_CACHE["data"][cache_key] = top_symbols
            _TOP_MOVERS_CACHE["time"][cache_key] = now
        
        return top_symbols
    except requests.exceptions.RequestException as e:
        _append_log_txt(f"[WARN] TARAYICI Network Hatası: {type(e).__name__} - {e}")
    except (ValueError, KeyError) as e:
        _append_log_txt(f"[WARN] TARAYICI Parse Hatası: {type(e).__name__} - {e}")
    except Exception as e:
        _append_log_txt(f"[ERROR] TARAYICI Beklenmeyen Hata: {type(e).__name__} - {e}")
    finally:
        fetch_top_movers._lock.release()
    return None

@binance_rate_limiter
def fetch_avg_price(exchange: str, symbol: str) -> Optional[float]:
    try:
        r=http().get(f"{base_url(exchange)}/api/v3/avgPrice", params={"symbol":symbol.upper()}, timeout=5)
        if r.ok: return float(r.json()["price"])
    except requests.exceptions.RequestException as e:
        _append_log_txt(f"[WARN] Avg Price Network Hatası ({symbol}): {type(e).__name__} - {e}")
    except (ValueError, KeyError) as e:
        _append_log_txt(f"[WARN] Avg Price Parse Hatası ({symbol}): {type(e).__name__} - {e}")
    except Exception as e:
        _append_log_txt(f"[ERROR] Avg Price Beklenmeyen Hata ({symbol}): {type(e).__name__} - {e}")
    return None

def patch_last_bar_with_live(df_in: pd.DataFrame, live_px: float) -> pd.DataFrame:
    df=df_in.copy()
    if len(df)==0 or np.isnan(live_px): return df
    i=-1
    df.iloc[i, df.columns.get_indexer(["high"])]=max(float(df["high"].iat[i]), live_px)
    df.iloc[i, df.columns.get_indexer(["low"]) ]=min(float(df["low"].iat[i]),  live_px)
    df.iloc[i, df.columns.get_indexer(["close"])]=live_px
    return df

@st.cache_data(show_spinner=False, ttl=86400)  # 24 saat cache - bu değerler nadiren değişir
@binance_rate_limiter  # Sonra rate limiter
def get_symbol_filters(exchange: str, symbol: str):
    try:
        r=http().get (f"{base_url(exchange)}/api/v3/exchangeInfo", params={"symbol":symbol}, timeout=10); r.raise_for_status()
        info=r.json()["symbols"][0]
        lot = next(f for f in info["filters"] if f["filterType"]=="LOT_SIZE")
        pf  = next(f for f in info["filters"] if f["filterType"]=="PRICE_FILTER")
        nf  = next((f for f in info["filters"] if f["filterType"] in ("MIN_NOTIONAL","NOTIONAL")), None)
        step=D(lot["stepSize"]); min_qty=D(lot["minQty"]); tick_size=D(pf["tickSize"])
        min_notional=D(str(nf.get("minNotional","0"))) if nf else D("0")
        return step, min_qty, tick_size, min_notional
    except requests.exceptions.RequestException as e:
        _append_log_txt(f"[WARN] Filters Network Hatası ({symbol}): {type(e).__name__} - {e}")
    except (KeyError, StopIteration, ValueError) as e:
        _append_log_txt(f"[WARN] Filters Parse Hatası ({symbol}): {type(e).__name__} - {e}")
    except Exception as e:
        _append_log_txt(f"[ERROR] Filters Beklenmeyen Hata ({symbol}): {type(e).__name__} - {e}")
    return D("0.001"), D("0.001"), D("0.000001"), D("10.0")

def _generate_client_order_id(symbol: str) -> str:
    sym_clean = symbol.replace("/", "_").replace("-", "_")
    return f"atlas-{sym_clean[:6]}-{uuid.uuid4().hex[:15]}"

# ============================================================================
# 🔧 RACE CONDITION FIX: Execution lock per symbol
# Prevents double-close when WS and REST both trigger simultaneously
# ============================================================================
_EXECUTION_LOCKS = {}  # {symbol: Lock}
_EXECUTION_LOCKS_LOCK = threading.Lock()

def _get_execution_lock(symbol: str) -> threading.Lock:
    """Get or create a per-symbol execution lock"""
    with _EXECUTION_LOCKS_LOCK:
        if symbol not in _EXECUTION_LOCKS:
            _EXECUTION_LOCKS[symbol] = threading.Lock()
        return _EXECUTION_LOCKS[symbol]

def _cleanup_execution_lock(symbol: str):
    """Remove execution lock after position is closed (memory cleanup)"""
    with _EXECUTION_LOCKS_LOCK:
        _EXECUTION_LOCKS.pop(symbol, None)


def _execute_sl_tp_order(symbol: str, pos: dict, close_reason: str, live_price: Decimal):
    """
    ✅ v10 HYBRID: Hayalet pozisyon kontrolü ve kısmi satış desteği eklendi
    ✅ BUG FIX: Pozisyon zaten kapatılmışsa işlem yapma (race condition koruması)
    ✅ NEW: Per-symbol execution lock prevents double-close
    ✅ v10.38 FIX: DRY-RUN modunda çalışma!
    """
    # ✅ v10.38 FIX: DRY-RUN modunda pozisyon kapatma yapma!
    with _global_settings_lock:
        dry_run_state = _GLOBAL_DATA_STORE.get("settings", {}).get("dry_run", True)
    
    if dry_run_state:
        _append_log_txt(f"⚠️ DRY-RUN: {symbol} {close_reason} - Gerçek SELL yapılmadı (simülasyon)")
        return
    
    # ✅ NEW: Acquire per-symbol execution lock (non-blocking check first)
    exec_lock = _get_execution_lock(symbol)
    
    # Try to acquire lock without blocking - if failed, another thread is already closing
    if not exec_lock.acquire(blocking=False):
        _append_log_txt(f"⚠️ SKIP: {symbol} close already in progress by another thread")
        return
    
    try:
        # ✅ CRITICAL: Pozisyon hala RAM'de var mı kontrol et
        with _global_positions_lock:
            current_pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
            
            # Pozisyon yoksa işlem yapma
            if not current_pos:
                _append_log_txt(f"⚠️ SKIP: {symbol} pozisyonu bulunamadı (global'de yok). Başka thread kapattı, atlanıyor.")
                return
            
            # Pozisyon zaten CLOSED ise işlem yapma
            current_status = current_pos.get("status", "OPEN")
            if current_status == "CLOSED":
                _append_log_txt(f"⚠️ SKIP: {symbol} pozisyonu zaten CLOSED durumunda. Close emri atlanıyor.")
                return
        
        _append_log_txt(f"POZİSYON KAPATMA ({close_reason}): {symbol} emri gönderiliyor. Fiyat: {live_price:.6f}")
        with _global_settings_lock:
            bot_settings = _GLOBAL_DATA_STORE["settings"].copy()
        api_key = bot_settings.get("api_key_input")
        secret = bot_settings.get("secret_input")
        exchange = bot_settings.get("exchange")
        
        client_order_id = _generate_client_order_id(symbol)

        # v10: HAYALET POZİSYON KONTROLÜ
        # Satılacak miktarı pozisyonun kendisinden al
        position_quantity = pos.get('qty', D(0))
        
        # Borsadaki gerçek bakiyeyi kontrol et
        try:
            base_asset = base_asset_of(symbol)
            wallet_balance = get_balance(exchange, api_key, secret, base_asset)
            
            if wallet_balance is not None:
                # Hayalet pozisyon tespiti
                if wallet_balance == 0:
                    _append_log_txt(f"👻 HAYALET POZİSYON: {symbol} bakiyesi 0. DB/RAM temizleniyor.")
                    # Pozisyonu temizle
                    with _global_positions_lock:
                        _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                    db_close_position(symbol)
                    exec_lock.release()  # ✅ Lock'u release et
                    return
                
                # v10 CRITICAL FIX: Always use actual wallet balance, not DB quantity
                if wallet_balance != position_quantity:
                    _append_log_txt(f"⚠️ MİKTAR UYUŞMAZLIĞI: DB:{position_quantity:.6f} ≠ Cüzdan:{wallet_balance:.6f}")
                    _append_log_txt(f"📊 USING WALLET BALANCE: {wallet_balance:.6f} (ignoring DB)")
                
                # ALWAYS use wallet balance (stepSize rounding handles precision)
                position_quantity = wallet_balance  # ✅ v10.18: Tamamını sat, dust bırakma
                _append_log_txt(f"✅ SELL AMOUNT: {position_quantity:.6f} (100% of wallet)")
                
        except Exception as e:
            _append_log_txt(f"⚠️ Bakiye kontrolü hatası: {e}")
            # If we can't get wallet balance, try DB quantity anyway
            _append_log_txt(f"⚠️ FALLBACK: Using DB quantity {position_quantity:.6f}")

        note, log_row = place_market_order_and_wait(
            exchange, api_key, secret, symbol, side="SELL", 
            quote_or_notional=position_quantity,
            ref_px=live_price, slip_block_thr=D("0.05"), force_live=False, 
            client_order_id=client_order_id
        )
        
        # 1. BAŞARI YOLU
        if log_row and log_row["ok"] == "🟢":
            # v10: KISMI SATIŞ KONTROLÜ
            is_partial = log_row.get("status") == "PARTIALLY_FILLED"
            if is_partial:
                executed_qty = D(str(log_row.get("executed_qty", "0")))
                original_qty = pos.get("qty", D(0))
                remaining_qty = original_qty - executed_qty
                
                # Minimum işlem miktarını kontrol et
                step, min_qty, _, _ = get_symbol_filters(exchange, symbol)
                
                if remaining_qty >= min_qty:
                    _append_log_txt(f"📦 KISMI SATIŞ: {symbol} - Satılan:{executed_qty}, Kalan:{remaining_qty}")
                    
                    # Pozisyonu güncelle (silme)
                    with _global_positions_lock:
                        if symbol in _GLOBAL_DATA_STORE["positions"]:
                            _GLOBAL_DATA_STORE["positions"][symbol]["qty"] = remaining_qty
                            _GLOBAL_DATA_STORE["positions"][symbol]["status"] = "OPEN"
                            _GLOBAL_DATA_STORE["positions"][symbol]["retry_count"] = 0
                            
                            # DB'ye güncellemeyi yaz
                            updated_pos = _GLOBAL_DATA_STORE["positions"][symbol].copy()
                    
                    db_save_position(symbol, updated_pos, priority=True)
                    send_telegram(f"📦 {symbol} KISMI SATIŞ\nSatılan: {executed_qty}\nKalan: {remaining_qty}")
                    return  # Pozisyon açık kalıyor
            
            # TAM SATIŞ - Normal kapatma
            # ✅ FIX #4: DB-FIRST, RAM-LAST (Prevents data loss on crash)
            try:
                db_close_position(symbol)
                db_write_success = True
                _append_log_txt(f"✅ DB UPDATE SUCCESS: {symbol} marked as CLOSED")
            except Exception as e:
                _append_log_txt(f"❌ CRITICAL DB ERROR: Failed to close {symbol} in DB - {e}")
                db_write_success = False
            
            # Step 2: Only remove from RAM if DB write succeeded
            if db_write_success:
                with _global_positions_lock:
                    if symbol in _GLOBAL_DATA_STORE["positions"]:
                        _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                        _append_log_txt(f"✅ RAM CLEANUP: {symbol} removed from memory")
            else:
                _append_log_txt(f"⚠️ RAM RETAINED: {symbol} kept in memory due to DB failure")
            
            _append_log_txt(f"POZİSYON KAPATILDI: {symbol} ({close_reason})")
            
            # ✅ v91: FLAG_EXIT state temizle
            try:
                clear_flag_exit_state(symbol)
            except:
                pass
            
            entry_price = pos.get('entry_price', D(0))
            pnl_pct = D(0)
            pnl_emoji = "💵"
            if entry_price > 0:
                exit_price = D(log_row['avg_price']); pnl_pct = (exit_price - entry_price) / entry_price * D(100)
                pnl_emoji = "💰" if pnl_pct >= 0 else "💸"
            
            # close_reason'dan kısa etiket çıkar
            if "TRAILING" in close_reason.upper():
                reason_short = "TRAIL-SL"
                reason_emoji = "📉"
            elif "TAKE-PROFIT" in close_reason.upper():
                reason_short = "TP"
                reason_emoji = "🎯"
            elif "FLAG_EXIT" in close_reason.upper():
                reason_short = "FLAG"
                reason_emoji = "🚩"
            elif "SMART_EXIT" in close_reason.upper():
                reason_short = "SMART"
                reason_emoji = "🧠"
            elif "PANIC" in close_reason.upper():
                reason_short = "PANIC"
                reason_emoji = "🚨"
            elif "STOP-LOSS" in close_reason.upper():
                reason_short = "SL"
                reason_emoji = "🛑"
            elif "SIGNAL" in close_reason.upper() or "EXIT" in close_reason.upper():
                reason_short = "EXIT"
                reason_emoji = "🔔"
            else:
                reason_short = close_reason[:10] if close_reason else "CLOSE"
                reason_emoji = "📤"
            
            msg = f"{reason_emoji} {symbol} {reason_short}\n"
            msg += f"📈 {float(entry_price):.6f} → {float(log_row['avg_price']):.6f}\n"
            msg += f"{pnl_emoji} {pnl_pct:+.2f}%"
            send_telegram(msg); send_webhook({"symbol":symbol,"side":"SELL","price":log_row['avg_price'], "status": close_reason, "pnl_pct": f"{pnl_pct:.2f}"})
            
            # ✅ v17: Trade Analytics Close
            try:
                close_trade_analytics(symbol, float(log_row['avg_price']), reason_short)
            except Exception as e:
                _append_log_txt(f"⚠️ Analytics Close Error: {e}")
            
            # ✅ v10.52: LWM RE-ENTRY - SL sonrası takip başlat
            # Sadece SL veya TRAILING-SL durumunda (TP'de başlatma)
            if "STOP-LOSS" in close_reason.upper() or "TRAILING" in close_reason.upper():
                # ✅ v9: Pozisyonun kaynağını geç (LWM_REENTRY ise waiting_drop atlanır)
                pos_source = pos.get("source", "AI")
                _start_lwm_tracking_after_sl(
                    symbol=symbol,
                    sl_exit_price=D(str(log_row['avg_price'])),
                    entry_price=entry_price,
                    source=pos_source
                )
        

        # 2. HATA YOLU (DURUMU ANALİZ ET)
        else:
            # ✅ v10 FIX: SKIP status kontrolü ekle
            is_skip_status = log_row and log_row.get("status") == "SKIP"
            is_insufficient_balance = note and ("bakiye yetersiz" in note.lower() or "insufficient" in note.lower() or "elde: 0" in note.lower())
            is_no_such_position = note and ("no such position" in note.lower() or "unknown order" in note.lower())
            is_min_notional_fail = note and ("min notional şartı" in note.lower() or "min qty şartı" in note.lower())
    
            # 2a. HATA: SKIP durumu = pozisyon hayalet, temizle
            if is_skip_status or is_insufficient_balance or is_min_notional_fail or is_no_such_position:
                log_reason = "Bakiye Yetersiz" if is_insufficient_balance else ("Pozisyon Bulunamadı (Binance)" if is_no_such_position else "Min Notional Hatası")
                _append_log_txt(f"HATA (SENKRONİZASYON): {symbol} {close_reason} emri BAŞARISIZ ({log_reason}). Pozisyon manuel kapatılmış veya mevcut değil. Temizleniyor.")
                
                # ✅ CRITICAL FIX: DB-FIRST, RAM-LAST ordering (like success path)
                try:
                    db_close_position(symbol)  # Step 1: DB first (persistent)
                    _append_log_txt(f"✅ DB SYNC: {symbol} marked CLOSED (error case)")
                    
                    # Step 2: RAM last (temporary)
                    with _global_positions_lock:
                        _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                    _append_log_txt(f"✅ RAM CLEANUP: {symbol} removed (error case)")
                    # Telegram mesajı kaldırıldı - gereksiz bildirim
                except Exception as e:
                    _append_log_txt(f"❌ ERROR during cleanup: {symbol} - {e}")
            
            
            # 2b. HATA (DENEME HAKKI BİTTİ): Pozisyonu dondur ve global'den sil
            elif current_retry_count >= MAX_RETRIES:
                _append_log_txt(f"KRİTİK HATA: {symbol} {close_reason} emri {MAX_RETRIES} denemede BAŞARISIZ OLDU! Pozisyon global depodan kaldırılıyor. (Hata: {note}). Lütfen elle kontrol edin.")
                
                # ✅ CRITICAL FIX: DB-FIRST, RAM-LAST ordering
                try:
                    pos["status"] = "FAILED_CLOSE"  # Mark as failed in DB
                    db_save_position(symbol, pos, priority=True)  # Step 1: DB first (persistent)
                    _append_log_txt(f"✅ DB SYNC: {symbol} marked FAILED_CLOSE")
                    
                    # Step 2: RAM last (temporary)
                    with _global_positions_lock:
                        _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                    _append_log_txt(f"✅ RAM CLEANUP: {symbol} removed (max retries)")
                except Exception as e:
                    _append_log_txt(f"❌ ERROR during FAILED_CLOSE: {symbol} - {e}")
                
                send_telegram(f"🚨 **KRİTİK UYARI:** {symbol} - {close_reason} emri {MAX_RETRIES} kez başarısız oldu. Manuel müdahale GEREKLİ. (Hata: {note})")
            
            # 2c. HATA (GEÇİCİ - DENEME HAKKI VAR): Sadece retry sayısını artır. Durum "CLOSING" olarak kalır.
            else:
                new_retry_count = current_retry_count + 1
                pos["retry_count"] = new_retry_count
                # pos["status"] = "OPEN" # <-- HATA BURADAYDI, KALDIRILDI
                
                _append_log_txt(f"HATA: {symbol} {close_reason} emri BAŞARISIZ! Durum 'CLOSING' olarak kalıyor. (Hata: {note}) - Retry: {new_retry_count}/{MAX_RETRIES}")
                
                with _global_positions_lock:
                    # Durumu "CLOSING" ve yeni retry_count ile güncelle
                    _GLOBAL_DATA_STORE["positions"][symbol] = pos 
                
                # DB'de de 'status=CLOSING' ve yeni 'retry_count'u kaydet
                db_save_position(symbol, pos, priority=True) # ✅ Kritik durum - SENKRON

    finally:
        # ✅ CRITICAL: Always release execution lock
        exec_lock.release()
        
        # ✅ Cleanup lock if position was successfully closed
        with _global_positions_lock:
            if symbol not in _GLOBAL_DATA_STORE["positions"]:
                _cleanup_execution_lock(symbol)
# ... ( _execute_sl_tp_order fonksiyonunuzun GÜNCEL HALİ burada bitiyor) ...


# ✅ v53.51 YENİ: PARTIAL TP (Kısmi Kar Al) Fonksiyonu
def _execute_partial_tp_order(symbol: str, pos: dict, tp_level: str, live_price: Decimal):
    """
    Partial TP (Kısmi Kar Al) - Pozisyonun %50'sini satış yapar.
    
    Args:
        symbol: Sembol
        pos: Pozisyon bilgisi
        tp_level: "TP1" veya "TP2"
        live_price: Güncel fiyat
    """
    # DRY-RUN kontrolü
    with _global_settings_lock:
        dry_run_state = _GLOBAL_DATA_STORE.get("settings", {}).get("dry_run", True)
    
    if dry_run_state:
        _append_log_txt(f"⚠️ DRY-RUN: {symbol} {tp_level} - Kısmi SELL yapılmadı (simülasyon)")
        return False
    
    # Per-symbol lock
    exec_lock = _get_execution_lock(symbol)
    if not exec_lock.acquire(blocking=False):
        _append_log_txt(f"⚠️ SKIP: {symbol} partial TP zaten işlemde")
        return False
    
    try:
        # Pozisyon kontrolü
        with _global_positions_lock:
            current_pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
            if not current_pos or current_pos.get("status") != "OPEN":
                return False
        
        # API bilgileri
        with _global_settings_lock:
            bot_settings = _GLOBAL_DATA_STORE["settings"].copy()
        api_key = bot_settings.get("api_key_input")
        secret = bot_settings.get("secret_input")
        exchange = bot_settings.get("exchange")
        
        # Satılacak miktar: Pozisyonun %50'si
        position_quantity = pos.get('qty', D(0))
        
        # Gerçek cüzdan bakiyesini kontrol et
        try:
            base_asset = base_asset_of(symbol)
            wallet_balance = get_balance(exchange, api_key, secret, base_asset)
            if wallet_balance and wallet_balance > 0:
                position_quantity = wallet_balance
        except:
            pass
        
        # %50 hesapla (step size'a yuvarla)
        step, min_qty, _, _ = get_symbol_filters(exchange, symbol)
        partial_qty = position_quantity / D(2)
        partial_qty = (partial_qty // step) * step  # Step size'a yuvarla
        
        if partial_qty < min_qty:
            _append_log_txt(f"⚠️ PARTIAL TP: {symbol} miktar çok küçük ({partial_qty} < {min_qty})")
            return False
        
        _append_log_txt(f"🎯 PARTIAL {tp_level}: {symbol} - %50 satış ({partial_qty}/{position_quantity})")
        
        client_order_id = _generate_client_order_id(symbol)
        note, log_row = place_market_order_and_wait(
            exchange, api_key, secret, symbol, side="SELL",
            quote_or_notional=partial_qty,
            ref_px=live_price, slip_block_thr=D("0.05"), force_live=False,
            client_order_id=client_order_id
        )
        
        if log_row and log_row["ok"] == "🟢":
            executed_qty = D(str(log_row.get("executed_qty", "0")))
            remaining_qty = position_quantity - executed_qty
            entry_price = pos.get('entry_price', D(0))
            
            # Pozisyonu güncelle
            with _global_positions_lock:
                if symbol in _GLOBAL_DATA_STORE["positions"]:
                    updated_pos = _GLOBAL_DATA_STORE["positions"][symbol].copy()
                    updated_pos["qty"] = remaining_qty
                    updated_pos["partial_tp1_hit"] = True
                    
                    # TP1 sonrası SL'yi breakeven'a çek (entry price)
                    if tp_level == "TP1":
                        updated_pos["sl"] = entry_price
                        _append_log_txt(f"🛡️ BREAKEVEN: {symbol} SL → {entry_price:.6f} (entry)")
                    
                    _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
                    db_save_position(symbol, updated_pos, priority=True)
            
            # PnL hesapla
            pnl_pct = D(0)
            if entry_price > 0:
                exit_price = D(log_row['avg_price'])
                pnl_pct = (exit_price - entry_price) / entry_price * D(100)
            
            msg = f"🎯 {symbol} PARTIAL {tp_level}\n"
            msg += f"📈 {float(entry_price):.6f} → {float(log_row['avg_price']):.6f}\n"
            msg += f"💰 {pnl_pct:+.2f}% ({executed_qty:.4f} satıldı)\n"
            msg += f"📦 Kalan: {remaining_qty:.4f}"
            send_telegram(msg)
            
            _append_log_txt(f"✅ PARTIAL {tp_level}: {symbol} tamamlandı! Satılan: {executed_qty}, Kalan: {remaining_qty}")
            return True
        else:
            _append_log_txt(f"❌ PARTIAL {tp_level}: {symbol} başarısız - {note}")
            return False
    
    except Exception as e:
        _append_log_txt(f"❌ PARTIAL TP HATA: {symbol} - {e}")
        return False
    
    finally:
        exec_lock.release()


# YENİ FONKSİYON (Tüm SL/TP mantığını merkezileştirir ve yarış durumunu çözer)
# BURASI GLOBAL ALAN (DOĞRU YER)
def _evaluate_position_sl_tp(symbol: str, live_price: Decimal, source: str = "WS") -> Tuple[Optional[dict], Optional[dict]]:
    """
    ✅ FIX #2: NO STALE DATA - Always read fresh position inside lock
    ✅ P0 FIX #1: SAFE LOCK with timeout
    Bir pozisyonun SL/TP durumunu değerlendirir (KİLİT ALIR).
    Dönüş: (kapatılacak_pozisyon, güncellenecek_db_pozisyonu)
    """
    with safe_lock(_global_settings_lock, lock_name="settings"):
        bot_settings = _GLOBAL_DATA_STORE.get("settings", {})

    if not bot_settings.get("enable_sl_tp", False):
        return None, None

    sl_tp_mode = bot_settings.get("sl_tp_mode_radio", "Sabit SL/TP")
    is_trailing_mode = (sl_tp_mode == "İz Süren Stop (Trailing SL)")
    sl_pct_val = D(str(bot_settings.get("sl_pct", 0.03))) / D(100)
    
    # ✅ v12.1 FIX: ATR-based açıkken trailing mesafesi de dinamik olmalı
    # Pozisyondaki original_sl_pct değerini kullan (varsa)
    atr_sl_enabled = bot_settings.get("atr_sl_enabled", False)
    
    MAX_RETRIES = 5

    close_reason = None
    pos_to_close = None
    pos_to_update_db = None

    # ✅ FIX #2: SINGLE LOCK - All operations inside one lock (no nested locks!)
    # ✅ P0 FIX #1: SAFE LOCK with timeout
    with safe_lock(_global_positions_lock, timeout=30, lock_name="positions"):
        # ✅ v10.10 FIX: Silinmiş pozisyonları atla (race condition önleme)
        with _deleted_positions_lock:
            if symbol in _DELETED_POSITIONS:
                return None, None
        
        # ✅ CRITICAL: ALWAYS read FRESH data from master source
        pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
        
        # 1. KORUMA: Pozisyon yoksa veya LONG değilse çık
        if not pos or pos["side"] != "LONG":
            return None, None
        
        # ✅ v12.1 FIX: ATR-based açıkken, pozisyona kaydedilmiş original_sl_pct kullan
        # Bu sayede trailing mesafesi de dinamik ATR değerine göre hesaplanır
        if atr_sl_enabled and is_trailing_mode:
            original_sl_pct = pos.get("original_sl_pct")
            if original_sl_pct and original_sl_pct > 0:
                sl_pct_val = D(str(original_sl_pct)) / D(100)
        
        # ✅ FIX #2: Work with a COPY to avoid mutation during logic checks
        # But ALWAYS re-read before writing back!
        current_status = pos.get("status", "OPEN")
        current_sl_price = pos.get("sl", D(0))
        current_hwm = pos.get("tp", D(0))
        
        # ✅ P0 FIX #3: STATE TIMEOUT - Prevent stuck UPDATING_SL
        if current_status == "UPDATING_SL":
            state_timestamp = pos.get("status_timestamp", 0)
            current_time = time.time()
            STATE_TIMEOUT = 60  # 60 seconds max
            
            if state_timestamp > 0 and (current_time - state_timestamp) > STATE_TIMEOUT:
                # Timeout! Force state back to OPEN
                _append_log_txt(f"⚠️ STATE TIMEOUT: {symbol} stuck in UPDATING_SL for {current_time - state_timestamp:.0f}s, forcing OPEN")
                pos_fresh = _GLOBAL_DATA_STORE["positions"].get(symbol)
                if pos_fresh:
                    # ✅ FORMAL VERIFICATION FIX-A: Use copy to avoid mutation
                    updated_pos = pos_fresh.copy()
                    updated_pos["status"] = "OPEN"
                    updated_pos["retry_count"] = 0
                    updated_pos.pop("status_timestamp", None)
                    _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
                return None, None
        
        # 2. ✅ KORUMA: UPDATING_SL durumunda özel mantık
        if current_status == "UPDATING_SL":
            # 2a. ÖNCE: SL tetiklenme kontrolü (en yüksek öncelik)
            if is_trailing_mode and live_price <= current_sl_price:
                # ✅ RE-READ before write (ensure fresh data)
                pos_fresh = _GLOBAL_DATA_STORE["positions"].get(symbol)
                if pos_fresh:
                    # ✅ FORMAL VERIFICATION FIX-A: Use copy to avoid mutation
                    updated_pos = pos_fresh.copy()
                    updated_pos["status"] = "CLOSING"
                    updated_pos["close_reason"] = f"TRAILING-STOP ({source})"
                    _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
                    return updated_pos.copy(), None
            
            # 2b. ✅ HWM daha da yükseldiyse güncellemeye devam et
            elif is_trailing_mode and live_price > current_hwm:
                new_sl_price = live_price * (D(1) - sl_pct_val)
                
                # Sadece SL gerçekten yükseldiyse güncelle
                if new_sl_price > current_sl_price:
                    # ✅ RE-READ before write (ensure fresh data)
                    pos_fresh = _GLOBAL_DATA_STORE["positions"].get(symbol)
                    if pos_fresh:
                        # ✅ FORMAL VERIFICATION FIX-A: Use copy to avoid mutation
                        updated_pos = pos_fresh.copy()
                        updated_pos["sl"] = new_sl_price
                        updated_pos["tp"] = live_price  # HWM'i de güncelle
                        updated_pos["retry_count"] = 0
                        # Status zaten UPDATING_SL, değiştirme (zincir devam etsin)
                        _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
                        
                        pos_to_update_db = updated_pos.copy()
                        _append_log_txt(f"TRAIL-ZİNCİR ({source}): {symbol} HWM+SL zincirleme güncellendi -> SL: {new_sl_price:.6f}, HWM: {live_price:.6f}")
                        return None, pos_to_update_db
            
            # 2c. Hiçbir koşul sağlanmadıysa bekle
            return None, None
        
        # 3. KORUMA: CLOSING, FAILED ve CLOSED durumlarında hiç dokunma
        # ✅ BUG FIX: CLOSED pozisyonları da atla (race condition önleme)
        if current_status in ("CLOSING", "FAILED_CLOSE", "CLOSED"):
            return None, None
        
        # Retry limit kontrolü (ayrı tutuldu, CLOSING olmayan ama retry bitmiş durumlar için)
        if pos.get("retry_count", 0) >= MAX_RETRIES:
            return None, None

        # 4. MANTIK: Trailing SL
        if is_trailing_mode:
            # Önce close kontrolü (daha öncelikli)
            if live_price <= current_sl_price:
                # ✅ v10.13 FIX: RAM'e yazmadan önce tekrar kontrol et (race condition)
                with _deleted_positions_lock:
                    if symbol in _DELETED_POSITIONS:
                        return None, None
                
                # ✅ RE-READ before write
                pos_fresh = _GLOBAL_DATA_STORE["positions"].get(symbol)
                if pos_fresh:
                    # ✅ FORMAL VERIFICATION FIX-A: Use copy to avoid mutation
                    updated_pos = pos_fresh.copy()
                    close_reason = f"TRAILING-STOP ({source})"
                    updated_pos["status"] = "CLOSING"
                    updated_pos["close_reason"] = close_reason
                    _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
                    pos_to_close = updated_pos.copy()
                
            # HWM aşıldıysa güncelle (close yoksa)
            elif live_price > current_hwm:
                # ✅ v10.13 FIX: RAM'e yazmadan önce tekrar kontrol et (race condition)
                with _deleted_positions_lock:
                    if symbol in _DELETED_POSITIONS:
                        return None, None
                
                # ✅ RE-READ before write (ensure fresh data)
                pos_fresh = _GLOBAL_DATA_STORE["positions"].get(symbol)
                if pos_fresh:
                    fresh_hwm = pos_fresh.get("tp", D(0))
                    fresh_sl = pos_fresh.get("sl", D(0))
                    
                    # HWM monotonic: Sadece artabilir
                    if live_price > fresh_hwm:
                        new_hwm = max(fresh_hwm, live_price)
                        new_sl_price = new_hwm * (D(1) - sl_pct_val)
                        
                        if new_sl_price > fresh_sl:
                            # ✅ FORMAL VERIFICATION FIX-A: Use copy to avoid mutation
                            updated_pos = pos_fresh.copy()
                            updated_pos["sl"] = new_sl_price
                            updated_pos["tp"] = new_hwm
                            updated_pos["retry_count"] = 0
                            updated_pos["status"] = "UPDATING_SL"
                            updated_pos["status_timestamp"] = time.time()  # ✅ P0 FIX #3: Track state entry time
                            _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
                            
                            pos_to_update_db = updated_pos.copy()
                            _append_log_txt(f"TRAIL ({source}): {symbol} HWM+SL güncellendi -> SL: {new_sl_price:.6f}, HWM: {new_hwm:.6f}")
        
        # 5. MANTIK: Sabit SL/TP + Partial TP
        else:
            # 5a. SL Kontrolü (her zaman öncelikli)
            if live_price <= current_sl_price:
                close_reason = f"STOP-LOSS ({source})"
            
            # ✅ v53.51 YENİ: Partial TP Kontrolü
            elif pos.get("partial_tp_enabled", False):
                partial_tp1_hit = pos.get("partial_tp1_hit", False)
                entry_price = pos.get("entry_price", D(0))
                original_sl_pct = pos.get("original_sl_pct", 2.0)
                sl_pct_decimal = D(str(original_sl_pct)) / D(100)
                
                # TP1 ve TP2 fiyatlarını hesapla
                tp1_mult = D(str(pos.get("partial_tp1_mult", 1.5)))
                tp2_mult = D(str(pos.get("partial_tp2_mult", 3.0)))
                tp1_price = entry_price * (D(1) + sl_pct_decimal * tp1_mult)
                tp2_price = entry_price * (D(1) + sl_pct_decimal * tp2_mult)
                
                if not partial_tp1_hit and live_price >= tp1_price:
                    # TP1'e ulaşıldı - %50 kısmi satış tetikle
                    _append_log_txt(f"🎯 PARTIAL TP1 TETİKLENDİ: {symbol} Fiyat={live_price:.6f} >= TP1={tp1_price:.6f}")
                    
                    # Kısmi satışı thread pool'da çalıştır (blocking olmasın)
                    _ORDER_EXECUTOR.submit(
                        _execute_partial_tp_order,
                        symbol, pos.copy(), "TP1", live_price
                    )
                    # NOT: Pozisyon açık kalıyor, close_reason set edilmiyor
                    
                elif partial_tp1_hit and live_price >= tp2_price:
                    # TP2'ye ulaşıldı - kalan %50'yi sat (tam kapatma)
                    close_reason = f"PARTIAL-TP2 ({source})"
                    _append_log_txt(f"🎯 PARTIAL TP2 TETİKLENDİ: {symbol} Fiyat={live_price:.6f} >= TP2={tp2_price:.6f}")
            
            # 5b. Normal TP Kontrolü (Partial TP kapalıysa)
            elif live_price >= pos.get("tp", D(0)):
                close_reason = f"TAKE-PROFIT ({source})"
            
            if close_reason:
                # ✅ v10.13 FIX: RAM'e yazmadan önce tekrar kontrol et (race condition)
                with _deleted_positions_lock:
                    if symbol in _DELETED_POSITIONS:
                        return None, None
                
                # ✅ RE-READ before write
                pos_fresh = _GLOBAL_DATA_STORE["positions"].get(symbol)
                if pos_fresh:
                    # ✅ FORMAL VERIFICATION FIX-A: Use copy to avoid mutation
                    updated_pos = pos_fresh.copy()
                    updated_pos["status"] = "CLOSING"
                    updated_pos["close_reason"] = close_reason
                    _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
                    pos_to_close = updated_pos.copy()

    # DÖNÜŞ: Kilit serbest bırakıldıktan sonra eylemleri döndür
    return pos_to_close, pos_to_update_db


def _check_sl_tp_for_symbol(symbol: str, live_price: Decimal):
    """
    ✅ BUG FIX: CLOSING pozisyonlar için tekrar order başlatma
    """
    lock_acquired = False
    try:
        with _CHECK_LOCKS_LOCK:
            if _CHECK_LOCKS.get(symbol, False):
                return
            _CHECK_LOCKS[symbol] = True
            lock_acquired = True

        # ✅ CRITICAL: Pozisyon zaten CLOSING ise işlem yapma
        with _global_positions_lock:
            current_pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
            if not current_pos:
                return
            
            current_status = current_pos.get("status", "OPEN")
            if current_status in ("CLOSING", "CLOSED"):
                # Pozisyon zaten kapatılma sürecinde, thread pool'da işleniyor
                return

        pos_to_close, pos_to_update_db = _evaluate_position_sl_tp(symbol, live_price, source="WS")

        # ✅ CLOSE İŞLEMİ: Senkron ve priority (kritik!)
        if pos_to_close:
            # ✅ CRITICAL: Status zaten CLOSING olarak işaretlendi (_evaluate_position_sl_tp'de)
            # RAM'den SİLME, sadece DB'ye kaydet (UI görebilsin)
            db_save_position(symbol, pos_to_close, priority=True)  # SENKRON YAZIM
            
            _append_log_txt(f"🔒 ORDER SUBMITTED: {symbol} close order thread başlatılıyor (status=CLOSING)")
            
            # ✅ P0 FIX #2: Use thread pool instead of creating new thread
            _ORDER_EXECUTOR.submit(
                _execute_sl_tp_order,
                symbol, pos_to_close, pos_to_close['close_reason'], live_price
            )

        # ✅ FIX #3: TRAILING SL GÜNCELLEME - SYNC write for critical state changes
        elif pos_to_update_db:
            # ✅ CRITICAL: If status is UPDATING_SL, write SYNC (crash safety!)
            current_status = pos_to_update_db.get("status", "OPEN")
            if current_status == "UPDATING_SL":
                db_save_position(symbol, pos_to_update_db, priority=True)  # SYNC WRITE!
            else:
                db_save_position(symbol, pos_to_update_db, priority=False)  # ASYNC OK
            
            # Status'u hemen OPEN'a döndür (memory'de) - AFTER sync write completes
            with _global_positions_lock:
                pos_latest = _GLOBAL_DATA_STORE["positions"].get(symbol)
                if pos_latest and pos_latest.get("status") == "UPDATING_SL":
                    # ✅ FORMAL VERIFICATION FIX-A: Use copy to avoid mutation
                    updated_pos = pos_latest.copy()
                    updated_pos["status"] = "OPEN"
                    _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
                    
    except Exception as e:
        _append_log_txt(f"⚠️ HATA (_check_sl_tp_for_symbol): {symbol} - {e}")
    finally:
        if lock_acquired:
            with _CHECK_LOCKS_LOCK:
                _CHECK_LOCKS.pop(symbol, None)  # ✅ MEMORY LEAK FIX: Remove key entirely


# ============================================================================
# ✅ v10.52: LWM RE-ENTRY HELPER FONKSİYONLARI
# ============================================================================

def _update_lwm_tracking(symbol: str, current_price: Decimal):
    """
    LWM takibini güncelle ve re-entry kontrolü yap.
    Her fiyat güncellemesinde çağrılır.
    """
    if not HAS_LWM_REENTRY:
        return
    
    try:
        lwm_mgr = get_lwm_manager()
        
        # Özellik aktif değilse çık
        if not lwm_mgr.is_enabled():
            return
        
        # Takip ediliyor mu?
        if symbol not in lwm_mgr.get_all_tracking():
            return
        
        # ✅ v9 CRITICAL: Pozisyon açıksa LWM takibini DURDUR!
        # Açık pozisyon varken LWM update yapılmamalı
        with _global_positions_lock:
            existing_pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
            if existing_pos and existing_pos.get("status") == "OPEN":
                # Pozisyon açık - LWM takibini geçici olarak atla
                # Pozisyon kapandığında start_tracking tekrar çağrılacak
                return
        
        # ✅ v53 FIX: Score Engine modunda SKOR değerini, AI modunda P_UP değerini kullan
        current_pup = 0.5  # Varsayılan
        try:
            with _global_settings_lock:
                ai_mode = _GLOBAL_DATA_STORE.get("settings", {}).get("ai_mode", "Score Engine (MTF)")
                
                if ai_mode == "Score Engine (MTF)":
                    # Score Engine: SKOR değerini 0-1 arasına normalize et
                    score_results = _GLOBAL_DATA_STORE.get("score_values", {})
                    score_val = score_results.get(symbol, 50)  # Default 50
                    current_pup = score_val / 100.0  # 0-100 → 0.0-1.0
                else:
                    # XGBoost modları: P_UP değerini kullan
                    pup_values = _GLOBAL_DATA_STORE.get("pup_values", {})
                    current_pup = pup_values.get(symbol, 0.5)
        except Exception as e:
            if random.randint(1, 100) == 1:
                _append_log_txt(f"⚠️ LWM P_UP/Skor okuma hatası ({symbol}): {e}")
        
        # LWM güncelle
        result = lwm_mgr.update(symbol, current_price, current_pup)
        
        # Re-entry sinyali var mı?
        if result == "REENTRY" and lwm_mgr.should_reentry(symbol):
            _handle_lwm_reentry(symbol, current_price, current_pup)
        
    except Exception as e:
        _append_log_txt(f"⚠️ LWM update hatası ({symbol}): {e}")


def _handle_lwm_reentry(symbol: str, current_price: Decimal, current_pup: float):
    """
    LWM Re-entry sinyali geldiğinde yeni pozisyon aç.
    
    ⚠️ DİKKAT: Bu fonksiyon otomatik AL emri verir!
    """
    if not HAS_LWM_REENTRY:
        return
    
    lwm_mgr = get_lwm_manager()
    tracking_data = lwm_mgr.get_tracking_data(symbol)
    
    if not tracking_data:
        return
    
    def _restore_ready_status():
        """
        Erken return durumunda status'u geri al.
        ✅ v95.1 FIX: SQLite'a kaydet (RAM değil!)
        should_reentry() status='stopped' yapar, filtre fail olunca geri almalıyız.
        """
        try:
            data = _lwm_db_get(symbol)
            if data and data.get('status') == 'stopped':
                data['status'] = 'ready_reentry'
                _lwm_db_save(symbol, data)
                if random.randint(1, 10) == 1:  # %10 örnekleme
                    _lwm_log(f"🔄 LWM STATUS RESTORE: {symbol} status='ready_reentry' (filtre başarısız)")
        except Exception as e:
            if random.randint(1, 100) == 1:
                _append_log_txt(f"⚠️ LWM RESTORE hatası ({symbol}): {e}")
    
    # ✅ v9 FIX: auto_trade ile aynı kontroller
    with _global_settings_lock:
        dry_run = _GLOBAL_DATA_STORE.get("settings", {}).get("dry_run", True)
        bot_settings = _GLOBAL_DATA_STORE["settings"].copy()
    
    # ✅ v52 FIX: Cooldown değerini global_settings'ten oku (UI ayarı)
    cooldown_seconds = bot_settings.get("cooldown_seconds", 60)
    
    # ✅ 1. COOLDOWN kontrolü
    with _global_positions_lock:
        last_buy_timestamps = _GLOBAL_DATA_STORE.get("last_buy_timestamps", {})
        last_buy_time = last_buy_timestamps.get(symbol, 0)
        current_time = time.time()
        
        if current_time - last_buy_time < cooldown_seconds:
            _append_log_txt(f"⏳ LWM COOLDOWN: {symbol} re-entry engellendi (son işlemden {current_time - last_buy_time:.1f}s geçti, cooldown: {cooldown_seconds}s)")
            _restore_ready_status()  # ✅ Status'u geri al
            return
        
        # ✅ 2. Quote bakiye yetersiz ban kontrolü (60 saniye ban)
        quote_ban_until = _GLOBAL_DATA_STORE.get("quote_insufficient_ban", {}).get(symbol, 0)
        if current_time < quote_ban_until:
            remaining = quote_ban_until - current_time
            _append_log_txt(f"🚫 LWM QUOTE BAN: {symbol} re-entry engellendi (bakiye yetersiz, {remaining:.0f}s kaldı)")
            _restore_ready_status()  # ✅ Status'u geri al
            return
        
        # ✅ 3. Max pozisyon limiti kontrolü
        current_pos_count = len(_GLOBAL_DATA_STORE["positions"])
        max_pos_limit = bot_settings.get("max_open_positions", 3)
        
        if current_pos_count >= max_pos_limit:
            _append_log_txt(f"🚫 LWM MAX POS: {symbol} re-entry engellendi (maks pozisyon: {max_pos_limit})")
            _restore_ready_status()  # ✅ Status'u geri al
            return
        
        # ✅ v52 FIX: Global filtreler SADECE lwm_use_filters açıksa uygulanır
        lwm_use_filters = bot_settings.get("lwm_use_filters", False)
        
        if lwm_use_filters:
            # ✅ Regime Filter kontrolü (Sadece BULL rejimde işlem yap)
            regime_filter_enabled = bot_settings.get("regime_filter", False)
            if regime_filter_enabled:
                try:
                    with _KLINE_CACHE_LOCK:
                        cached_df = _KLINE_CACHE["data"].get(symbol)
                    
                    if cached_df is not None and len(cached_df) >= 30:
                        regime = detect_market_regime(cached_df)
                        # ✅ v29 FIX: Sadece BEAR'da engelle, RANGE'de izin ver
                        if regime == "bear":
                            _append_log_txt(f"🐻 LWM REGIME FILTER: {symbol} re-entry engellendi (Rejim: BEAR)")
                            _restore_ready_status()  # ✅ Status'u geri al
                            return
                    else:
                        _append_log_txt(f"⚠️ LWM REGIME: {symbol} için KLINE verisi yok, regime kontrolü atlandı")
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM REGIME: {symbol} kontrol hatası: {e}")
            
            # ✅ v38 YENİ: Düşük ADX Filtresi kontrolü
            low_adx_block = bot_settings.get("low_adx_block", False)
            if low_adx_block:
                try:
                    with _KLINE_CACHE_LOCK:
                        cached_df = _KLINE_CACHE["data"].get(symbol)
                    
                    if cached_df is not None and len(cached_df) >= 30:
                        adx_threshold = float(bot_settings.get("adx_threshold", 25))
                        _, adx_val = detect_market_regime(cached_df, return_adx=True, adx_threshold=adx_threshold)
                        
                        if adx_val < adx_threshold:
                            _append_log_txt(f"📉 LWM LOW ADX FILTER: {symbol} re-entry engellendi (ADX={adx_val:.1f} < {adx_threshold})")
                            _restore_ready_status()  # ✅ Status'u geri al
                            return
                    else:
                        _append_log_txt(f"⚠️ LWM ADX: {symbol} için KLINE verisi yok, ADX kontrolü atlandı")
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM ADX: {symbol} kontrol hatası: {e}")
            
            # ✅ v38 YENİ: MACD Rising Filtresi kontrolü
            # ✅ v80.1 FIX: BPS formatı - düşük fiyatlı coinler için (PEPE, BONK, FLOKI)
            macd_rising_filter = bot_settings.get("macd_rising_filter", True)  # ✅ v76.1: default AÇIK
            if macd_rising_filter:
                try:
                    with _KLINE_CACHE_LOCK:
                        cached_df = _KLINE_CACHE["data"].get(symbol)
                    
                    if cached_df is not None and len(cached_df) >= 30:
                        # MACD Histogram hesapla
                        close_prices = cached_df["close"].astype(float)
                        current_price = float(close_prices.iloc[-1])
                        ema12 = close_prices.ewm(span=12, adjust=False).mean()
                        ema26 = close_prices.ewm(span=26, adjust=False).mean()
                        macd_line = ema12 - ema26
                        signal_line = macd_line.ewm(span=9, adjust=False).mean()
                        histogram = macd_line - signal_line
                        
                        macd_hist = float(histogram.iloc[-1]) if not pd.isna(histogram.iloc[-1]) else 0.0
                        macd_hist_prev = float(histogram.iloc[-2]) if len(histogram) >= 2 and not pd.isna(histogram.iloc[-2]) else 0.0
                        
                        # ✅ v80.1 FIX: BPS formatına çevir
                        macd_hist_bps = (macd_hist / current_price) * 10000 if current_price > 0 else 0.0
                        macd_hist_prev_bps = (macd_hist_prev / current_price) * 10000 if current_price > 0 else 0.0
                        
                        # MACD Rising: Histogram BPS > 0 VE yükseliyor
                        macd_ok = (macd_hist_bps > 0) and (macd_hist_bps > macd_hist_prev_bps)
                        
                        if not macd_ok:
                            _append_log_txt(f"📊 LWM MACD RISING FILTER: {symbol} re-entry engellendi (Hist={macd_hist_bps:.2f}bps, Prev={macd_hist_prev_bps:.2f}bps)")
                            _restore_ready_status()  # ✅ Status'u geri al
                            return
                    else:
                        _append_log_txt(f"⚠️ LWM MACD: {symbol} için KLINE verisi yok, MACD kontrolü atlandı")
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM MACD: {symbol} kontrol hatası: {e}")
            
            # ✅ SMC Filtresi kontrolü
            smc_filter_enabled = bot_settings.get("smc_filter", False)
            if smc_filter_enabled:
                try:
                    with _KLINE_CACHE_LOCK:
                        cached_df = _KLINE_CACHE["data"].get(symbol)
                    
                    if cached_df is not None and len(cached_df) >= 50:
                        smc_min_strength = bot_settings.get("smc_min_strength", 1)
                        smc_result = get_smc_signal(cached_df, min_strength=smc_min_strength, symbol=symbol)
                        
                        if smc_result["signal"] is None:
                            _append_log_txt(f"🧠 LWM SMC FILTER: {symbol} re-entry engellendi (SMC sinyali yok)")
                            _restore_ready_status()  # ✅ Status'u geri al
                            return
                        elif smc_result["signal"] != "BUY":
                            _append_log_txt(f"🧠 LWM SMC FILTER: {symbol} re-entry engellendi (SMC: {smc_result['signal']})")
                            _restore_ready_status()  # ✅ Status'u geri al
                            return
                    else:
                        _append_log_txt(f"⚠️ LWM SMC: {symbol} için yeterli KLINE verisi yok, SMC kontrolü atlandı")
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM SMC: {symbol} kontrol hatası: {e}")
            
            # ═══════════════════════════════════════════════════════════════════
            # ✅ v53.67 YENİ: LEADING (ÖNCÜ) GÖSTERGE FİLTRELERİ
            # Dip alımı için BULLISH sinyaller aranır
            # ═══════════════════════════════════════════════════════════════════
            
            # ✅ 4a. BULLISH DIVERGENCE Filter
            lwm_bullish_div_filter = bot_settings.get("lwm_bullish_div_filter", False)
            if lwm_bullish_div_filter:
                try:
                    with _KLINE_CACHE_LOCK:
                        cached_df = _KLINE_CACHE["data"].get(symbol)
                    
                    if cached_df is not None and len(cached_df) >= 30:
                        close_series = cached_df["close"].astype(float)
                        # RSI hesapla
                        delta = close_series.diff()
                        gain = delta.where(delta > 0, 0).rolling(window=14).mean()
                        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                        rs = gain / loss.replace(0, 0.0001)
                        rsi_series = 100 - (100 / (1 + rs))
                        
                        div_result = detect_rsi_divergence_leading(close_series, rsi_series, lookback=20)
                        bullish_div = div_result.get("bullish", 0)
                        
                        if bullish_div < 0.20:  # Bullish divergence yoksa veya zayıfsa
                            _append_log_txt(f"📉 LWM BULLISH DIV FILTER: {symbol} re-entry engellendi (BullishDiv={bullish_div:.0%} < 20%)")
                            _restore_ready_status()
                            return
                        # v70: OK debug log kaldırıldı
                    else:
                        _append_log_txt(f"⚠️ LWM DIV: {symbol} için KLINE verisi yok, divergence kontrolü atlandı")
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM DIV: {symbol} kontrol hatası: {e}")
            
            # ✅ 4b. BUY PRESSURE (Volume Spike) Filter
            lwm_buy_pressure_filter = bot_settings.get("lwm_buy_pressure_filter", False)
            if lwm_buy_pressure_filter:
                try:
                    with _KLINE_CACHE_LOCK:
                        cached_df = _KLINE_CACHE["data"].get(symbol)
                    
                    if cached_df is not None and len(cached_df) >= 25:
                        vol_result = detect_volume_spike_leading(cached_df, lookback=20, spike_threshold=1.0)
                        
                        # BUY_PRESSURE yoksa engelle (has_spike ve direction kontrolü)
                        has_buy_pressure = vol_result.get("has_spike") and vol_result.get("direction") == "BUY_PRESSURE"
                        
                        if not has_buy_pressure:
                            direction = vol_result.get("direction", "NEUTRAL")
                            spike_ratio = vol_result.get("spike_ratio", 1.0)
                            _append_log_txt(f"📊 LWM BUY PRESSURE FILTER: {symbol} re-entry engellendi (Dir={direction}, Spike={spike_ratio:.1f}x)")
                            _restore_ready_status()
                            return
                        # v70: OK debug log kaldırıldı
                    else:
                        _append_log_txt(f"⚠️ LWM VOL: {symbol} için KLINE verisi yok, volume kontrolü atlandı")
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM VOL: {symbol} kontrol hatası: {e}")
            
            # ✅ 4c. BULLISH STM (Short-Term Momentum) Filter
            lwm_bullish_stm_filter = bot_settings.get("lwm_bullish_stm_filter", False)
            if lwm_bullish_stm_filter:
                try:
                    with _KLINE_CACHE_LOCK:
                        cached_df = _KLINE_CACHE["data"].get(symbol)
                    
                    if cached_df is not None and len(cached_df) >= 10:
                        stm_result = detect_short_term_momentum_leading(cached_df, lookback=7)
                        stm_direction = stm_result.get("direction", "FLAT")
                        
                        # UP veya STRONG_UP değilse engelle
                        if stm_direction not in ["UP", "STRONG_UP"]:
                            mom_pct = stm_result.get("momentum_pct", 0)
                            _append_log_txt(f"📉 LWM BULLISH STM FILTER: {symbol} re-entry engellendi (Dir={stm_direction}, Mom={mom_pct:+.1f}%)")
                            _restore_ready_status()
                            return
                        # v70: OK debug log kaldırıldı
                    else:
                        _append_log_txt(f"⚠️ LWM STM: {symbol} için KLINE verisi yok, STM kontrolü atlandı")
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM STM: {symbol} kontrol hatası: {e}")
            
            # ✅ 4d. BULLISH CANDLE Pattern Filter
            lwm_bullish_candle_filter = bot_settings.get("lwm_bullish_candle_filter", False)
            if lwm_bullish_candle_filter:
                try:
                    with _KLINE_CACHE_LOCK:
                        cached_df = _KLINE_CACHE["data"].get(symbol)
                    
                    if cached_df is not None and len(cached_df) >= 5:
                        candle_result = detect_candle_patterns_leading(cached_df)
                        candle_direction = candle_result.get("direction", "NEUTRAL")
                        
                        # BULLISH pattern yoksa engelle
                        if candle_direction != "BULLISH":
                            pattern = candle_result.get("pattern", "NONE")
                            _append_log_txt(f"🕯️ LWM BULLISH CANDLE FILTER: {symbol} re-entry engellendi (Pattern={pattern}, Dir={candle_direction})")
                            _restore_ready_status()
                            return
                        # v70: OK debug log kaldırıldı
                    else:
                        _append_log_txt(f"⚠️ LWM CANDLE: {symbol} için KLINE verisi yok, candle kontrolü atlandı")
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM CANDLE: {symbol} kontrol hatası: {e}")
            
            # ✅ v95 YENİ: UI BUY SİNYALİ FİLTRESİ
            # Watchlist'teki "Sinyal" sütununda BUY görünmüyorsa re-entry engelle
            lwm_ui_buy_signal_filter = bot_settings.get("lwm_ui_buy_signal_filter", True)  # Default AÇIK
            if lwm_ui_buy_signal_filter:
                try:
                    ui_signal = _GLOBAL_DATA_STORE.get("ui_signals", {}).get(symbol, "NÖTR")
                    
                    if ui_signal != "BUY":
                        _append_log_txt(f"🎯 LWM UI BUY SIGNAL FILTER: {symbol} re-entry engellendi (UI Sinyal={ui_signal}, BUY gerekli)")
                        _restore_ready_status()
                        return
                    # v95: BUY sinyali var, devam et
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM UI SIGNAL: {symbol} kontrol hatası: {e}")
        
        # ✅ 5. Mevcut pozisyon kontrolü
        existing_pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
        if existing_pos:
            _append_log_txt(f"🚫 LWM MEVCUT POZ: {symbol} re-entry engellendi (zaten pozisyon var)")
            lwm_mgr.stop_tracking(symbol, "position_exists")  # ✅ Takibi tamamen durdur
            return
        
        # ✅ 5. Timestamp'i HEMEN güncelle (diğer thread'ler görsün)
        if "last_buy_timestamps" not in _GLOBAL_DATA_STORE:
            _GLOBAL_DATA_STORE["last_buy_timestamps"] = {}
        _GLOBAL_DATA_STORE["last_buy_timestamps"][symbol] = current_time
    
    _lwm_log(f"🚀 LWM RE-ENTRY: {symbol}")
    # ✅ v82.1 FIX: tracking_data artık dict, class attribute değil
    _append_log_txt(f"   Orijinal SL: {tracking_data.get('sl_exit_price', 0):.6f}")
    _append_log_txt(f"   LWM (Dip): {tracking_data.get('lwm', 0):.6f}")
    _append_log_txt(f"   Re-entry Fiyat: {current_price:.6f}")
    _append_log_txt(f"   P_UP: {current_pup:.3f}")
    
    if dry_run:
        _append_log_txt(f"⚠️ DRY-RUN: {symbol} LWM re-entry - Gerçek AL yapılmadı")
        lwm_mgr.mark_reentry_done(symbol)
        # ✅ v82.2 FIX: float-Decimal type mismatch düzeltildi
        sl_exit = float(tracking_data.get('sl_exit_price', 0))
        current_price_f = float(current_price)
        savings_pct = ((sl_exit - current_price_f) / sl_exit * 100) if sl_exit > 0 else 0
        send_telegram(f"🔍 [DRY-RUN] LWM Re-entry: {symbol}\n"
                      f"Fiyat: {current_price_f:.6f}\n"
                      f"Tasarruf: %{savings_pct:.2f}")
        return
    
    # Gerçek AL emri
    try:
        api_key = bot_settings.get("api_key_input")
        secret = bot_settings.get("secret_input")
        exchange = bot_settings.get("exchange")
        # ✅ v12.1 FIX: trade_size_usdt yerine doğru değişken kullanılıyor
        trade_amount_type = bot_settings.get("trade_amount_type", "Sabit Miktar")
        if trade_amount_type == "Sabit Miktar":
            trade_size_usdt = D(str(bot_settings.get("trade_amount_fixed", 50.0)))
        else:
            # Yüzdesel mod - varsayılan 50 USDT kullan (LWM için sabit daha güvenli)
            trade_size_usdt = D(str(bot_settings.get("trade_amount_fixed", 50.0)))
        
        # ✅ v52 FIX: ATR SL/TP desteği (auto_trade ile aynı)
        sl_pct_raw = float(bot_settings.get("sl_pct", 0.03))
        tp_pct_raw = float(bot_settings.get("tp_pct", 3))
        atr_sl_enabled = bot_settings.get("atr_sl_enabled", False)
        
        if atr_sl_enabled:
            # ATR değerlerini al (cache veya yerinde hesapla)
            dynamic_sltp_data = _GLOBAL_DATA_STORE.get("dynamic_sltp", {}).get(symbol, {})
            if dynamic_sltp_data and time.time() - dynamic_sltp_data.get("timestamp", 0) < 300:
                sl_pct_raw = dynamic_sltp_data.get("sl_pct", sl_pct_raw)
                tp_pct_raw = dynamic_sltp_data.get("tp_pct", tp_pct_raw)
                _append_log_txt(f"📊 LWM ATR SL/TP (cache): {symbol} - SL={sl_pct_raw:.1f}%, TP={tp_pct_raw:.1f}%")
            else:
                # Yerinde hesapla
                try:
                    atr_sl_mult = bot_settings.get("atr_sl_mult", 3.5)
                    atr_tp_mult = bot_settings.get("atr_tp_mult", 7.0)  # ✅ BACKTEST UYUMLU: 7.0
                    with _KLINE_CACHE_LOCK:
                        cached_df = _KLINE_CACHE["data"].get(symbol)
                    if cached_df is not None and len(cached_df) >= 30:
                        dynamic_sl, dynamic_tp = calculate_dynamic_sl_tp(cached_df, atr_sl_mult, atr_tp_mult)
                        if dynamic_sl > 0:
                            sl_pct_raw = dynamic_sl
                            tp_pct_raw = dynamic_tp
                            _append_log_txt(f"📊 LWM ATR SL/TP (hesaplandı): {symbol} - SL={sl_pct_raw:.1f}%, TP={tp_pct_raw:.1f}%")
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM ATR hesaplama hatası: {e}")
        
        sl_pct = D(str(sl_pct_raw)) / D(100)
        tp_pct = D(str(tp_pct_raw)) / D(100)
        sl_tp_mode = bot_settings.get("sl_tp_mode_radio", "Sabit SL/TP")
        is_trailing = sl_tp_mode == "İz Süren Stop (Trailing SL)"
        
        client_order_id = _generate_client_order_id(symbol)
        
        # Market AL emri
        note, log_row = place_market_order_and_wait(
            exchange, api_key, secret, symbol, side="BUY",
            quote_or_notional=trade_size_usdt,
            ref_px=current_price, slip_block_thr=D("0.03"),
            client_order_id=client_order_id
        )
        
        if log_row and log_row["ok"] == "🟢":
            # Pozisyon açıldı!
            entry_price = D(str(log_row["avg_price"]))
            qty = D(str(log_row["executed_qty"]))
            
            # SL/TP hesapla (trailing modda tp = entry_price = HWM başlangıcı)
            sl_price = entry_price * (D(1) - sl_pct)
            tp_price = entry_price * (D(1) + tp_pct) if not is_trailing else entry_price
            
            # ✅ v9 FIX: auto_trade ile aynı pozisyon yapısı
            # ✅ v52 FIX: original_sl_pct ve atr_sl_enabled eklendi (trailing modda gerekli)
            new_pos = {
                "symbol": symbol,
                "side": "LONG",  # ✅ KRITIK: Trailing SL için gerekli!
                "entry_price": entry_price,
                "qty": qty,
                "sl": sl_price,
                "tp": tp_price,  # Trailing modda bu HWM olarak kullanılır
                "status": "OPEN",
                "retry_count": 0,
                "opened_at": time.time(),
                "source": "LWM_REENTRY",
                # ✅ v82.1 FIX: dict erişimi
                "original_sl_price": float(tracking_data.get('sl_exit_price', 0)),
                "lwm_price": float(tracking_data.get('lwm', 0)),
                "original_sl_pct": float(sl_pct_raw),  # ✅ v52 FIX: Trailing SL için
                "atr_sl_enabled": atr_sl_enabled,       # ✅ v52 FIX: ATR modu bilgisi
            }
            
            # ✅ v9 FIX: Race condition kontrolü
            with _global_positions_lock:
                current = _GLOBAL_DATA_STORE["positions"].get(symbol, {})
                if current.get("status") == "OPEN" and current.get("side") == "LONG":
                    _append_log_txt(f"⚠️ LWM RACE: {symbol} pozisyon zaten açık!")
                    lwm_mgr.mark_reentry_done(symbol)
                    return
                
                _GLOBAL_DATA_STORE["positions"][symbol] = new_pos
                
                # Silinmiş listesinden çıkar
                with _deleted_positions_lock:
                    _DELETED_POSITIONS.discard(symbol)
            
            db_save_position(symbol, new_pos, priority=True)
            
            # ✅ v17: Trade Analytics Entry (LWM Re-entry)
            try:
                score_result = st.session_state.get(f"_score_result_{symbol}", {})
                raw_data = score_result.get("raw_data", {})
                analytics = score_result.get("analytics", {})  # ✅ v40.2 NEW
                save_trade_analytics_entry(
                    symbol=symbol,
                    entry_price=float(entry_price),
                    entry_score=int(score_result.get("score", 50)),
                    rsi_15m=float(raw_data.get("15m", {}).get("rsi", 50)),  # ✅ v40.1 FIX: Doğru nested key
                    rsi_1h=float(raw_data.get("1h", {}).get("rsi", 50)),    # ✅ v40.1 FIX: Doğru nested key
                    rsi_4h=float(raw_data.get("4h", {}).get("rsi", 50)),    # ✅ v40.1 FIX: Doğru nested key
                    adx_15m=float(raw_data.get("15m", {}).get("adx", 25)),  # ✅ v40.1 NEW: ADX kaydı
                    adx_1h=float(raw_data.get("1h", {}).get("adx", 25)),    # ✅ v40.1 NEW: ADX kaydı
                    adx_4h=float(raw_data.get("4h", {}).get("adx", 25)),    # ✅ v40.1 NEW: ADX kaydı
                    macd_hist=float(analytics.get("macd_hist", 0)),         # ✅ v40.2 NEW
                    macd_rising=int(analytics.get("macd_rising", 0)),       # ✅ v40.2 NEW
                    volume_ratio=float(analytics.get("volume_ratio", 0)),   # ✅ v40.2 NEW
                    bb_position=float(analytics.get("bb_position", 0)),     # ✅ v40.2 NEW
                    ema_aligned=int(analytics.get("ema_aligned", 0)),       # ✅ v40.2 NEW
                    trend_score=float(analytics.get("trend_score", 0)),     # ✅ v40.2 NEW
                    reg_score=float(analytics.get("reg_score", 0)),         # ✅ v40.2 NEW
                    regime="LWM",  # LWM özel rejim
                    trade_type="LWM",
                    sl_pct=float(sl_pct_raw),
                    tp_pct=float(tp_pct_raw) if 'tp_pct_raw' in dir() else 9.0
                )
            except Exception as e:
                _append_log_txt(f"⚠️ LWM Analytics Entry Error: {e}")
            
            # LWM'i işaretle
            lwm_mgr.mark_reentry_done(symbol)
            
            # Bildirim
            # ✅ v82.2 FIX: float-Decimal type mismatch düzeltildi
            sl_exit = float(tracking_data.get('sl_exit_price', 0))
            entry_price_f = float(entry_price)
            savings_pct = ((sl_exit - entry_price_f) / sl_exit * 100) if sl_exit > 0 else 0
            msg = f"🔄 LWM RE-ENTRY: {symbol}\n"
            msg += f"💰 Giriş: {entry_price_f:.6f}\n"
            msg += f"📉 Orijinal SL: {sl_exit:.6f}\n"
            msg += f"✅ Tasarruf: %{savings_pct:.2f}"
            send_telegram(msg)
            
            _append_log_txt(f"✅ LWM RE-ENTRY BAŞARILI: {symbol} @ {entry_price:.6f}")
        else:
            _append_log_txt(f"❌ LWM RE-ENTRY BAŞARISIZ: {symbol} - {note}")
            # Takibi durdur (hata durumunda)
            lwm_mgr.stop_tracking(symbol, "order_failed")
            
    except Exception as e:
        _append_log_txt(f"❌ LWM RE-ENTRY HATA: {symbol} - {e}")
        # ✅ v9 FIX: Exception durumunda da takibi temizle
        try:
            lwm_mgr.stop_tracking(symbol, "exception")
        except Exception as stop_err:
            if random.randint(1, 100) == 1:
                _append_log_txt(f"⚠️ LWM stop_tracking hatası ({symbol}): {stop_err}")
        import traceback
        traceback.print_exc()


def _start_lwm_tracking_after_sl(symbol: str, sl_exit_price: Decimal, entry_price: Decimal, source: str = "AI"):
    """
    SL tetiklendikten sonra LWM takibini başlat.
    _execute_sl_tp_order'dan çağrılır.
    
    Args:
        source: Pozisyonun kaynağı ("AI" veya "LWM_REENTRY")
                LWM_REENTRY ise waiting_drop atlanır, direkt tracking_lwm'e başlar
    """
    # v70: Debug log kaldırıldı
    
    if not HAS_LWM_REENTRY:
        _append_log_txt(f"⚠️ LWM SL: {symbol} HAS_LWM_REENTRY=False, atlanıyor")
        return
    
    try:
        lwm_mgr = get_lwm_manager()
        
        # ✅ v53.52 FIX: Hem config hem global_settings kontrol et (race condition fix)
        # Bazen UI güncellemesi config'e geç yansıyabiliyor
        lwm_enabled_config = lwm_mgr.config.get("enabled", False)
        lwm_enabled_global = False
        try:
            with _global_settings_lock:
                lwm_enabled_global = _GLOBAL_DATA_STORE.get("settings", {}).get("lwm_enabled", False)
        except:
            pass
        
        # Herhangi biri True ise devam et
        if not (lwm_enabled_config or lwm_enabled_global):
            _append_log_txt(f"⚠️ LWM SL: {symbol} 'LWM Re-entry' checkbox kapalı, atlanıyor")
            return
        
        # ✅ v53 FIX: Score Engine modunda SKOR, AI modunda P_UP değerini kullan
        current_pup = 0.5  # Varsayılan
        try:
            with _global_settings_lock:
                ai_mode = _GLOBAL_DATA_STORE.get("settings", {}).get("ai_mode", "Score Engine (MTF)")
                
                if ai_mode == "Score Engine (MTF)":
                    # Score Engine: SKOR değerini 0-1 arasına normalize et
                    score_results = _GLOBAL_DATA_STORE.get("score_values", {})
                    score_val = score_results.get(symbol, 50)
                    current_pup = score_val / 100.0
                    # v70: Debug log kaldırıldı
                else:
                    # XGBoost modları: P_UP değerini kullan
                    pup_values = _GLOBAL_DATA_STORE.get("pup_values", {})
                    current_pup = pup_values.get(symbol, 0.5)
                    # v70: Debug log kaldırıldı
        except Exception as e:
            _append_log_txt(f"⚠️ LWM SL P_UP/Skor okuma hatası: {e}")
        
        # ✅ v40.3 FIX: Her zaman düşüş bekle (source ne olursa olsun)
        # v9'daki hata: LWM_REENTRY source'u için skip_waiting=True yapılıyordu
        # Bu, Min Düşüş kontrolünün atlanmasına ve erken re-entry'ye yol açıyordu
        skip_waiting = False
        
        # LWM takibini başlat
        success, reason = lwm_mgr.start_tracking(
            symbol=symbol,
            sl_exit_price=sl_exit_price,
            current_pup=current_pup,
            entry_price=entry_price,
            skip_waiting_drop=skip_waiting
        )
        if success:
            _append_log_txt(f"🔄 LWM SL: {symbol} SL sonrası takip başlatıldı @ {sl_exit_price:.6f} (WAITING_DROP)")
        else:
            _append_log_txt(f"⚠️ LWM SL: {symbol} takip başlatılamadı (sebep: {reason})")
        
    except Exception as e:
        _append_log_txt(f"⚠️ LWM SL start_tracking hatası: {e}")


# ============================================================================
# 🆕 YENİ EKLENDİ: Açık Pozisyonlar İçin REST API Fiyat İzleme
# ============================================================================

def _fetch_live_price_rest(symbol: str) -> Optional[Decimal]:
    """Binance REST API'den anlık fiyat çeker."""
    try:
        # ✅ Use centralized API_CONFIG
        base_url = API_CONFIG["binance_com"]["rest_url"]
        url = f"{base_url}/api/v3/ticker/price?symbol={symbol}"
        response = requests.get(url, timeout=API_CONFIG["timeouts"]["http_request"])
        
        if response.status_code == 200:
            data = response.json()
            return Decimal(str(data["price"]))
        else:
            return None
    except Exception as e:
        return None


def _monitor_position_prices_worker():
    """
    🔥 KRİTİK YENİ FONKSİYON - Watchlist dışındaki pozisyonlar için HWM güncellemesi
    """
    _append_log_txt("🔄 Pozisyon Fiyat İzleme Thread'i başlatıldı")
    
    while _POSITION_PRICE_MONITOR_STATE["running"]:
        try:
            # ✅ v53.46 YENİ: Shadow Trading otomatik güncelleme (her 30 saniyede)
            # enable_sl_tp kapalı olsa bile shadow trade'ler güncellenmeli
            try:
                if not hasattr(_monitor_position_prices_worker, '_shadow_last_update'):
                    _monitor_position_prices_worker._shadow_last_update = 0
                
                now_ts = time.time()
                if now_ts - _monitor_position_prices_worker._shadow_last_update >= 30:
                    # ✅ v53.52 FIX: Shadow trading kontrolü - thread-safe helper kullan
                    shadow_enabled = _is_shadow_trading_enabled()
                    
                    if shadow_enabled:
                        # WS'den tüm fiyatları al
                        current_prices = {}
                        with _global_ws_data_lock:
                            for sym, ws_data in _GLOBAL_DATA_STORE.get("ws_data", {}).items():
                                if ws_data and "live_price" in ws_data:
                                    current_prices[sym] = ws_data["live_price"]
                        
                        if current_prices:
                            update_shadow_trades(current_prices)
                    
                    _monitor_position_prices_worker._shadow_last_update = now_ts
            except Exception as e:
                pass  # Shadow hatasında ana işlemi engelleme
            
            with _global_settings_lock:
                bot_settings = _GLOBAL_DATA_STORE.get("settings", {})
                enable_sl_tp = bot_settings.get("enable_sl_tp", False)
            
            if not enable_sl_tp:
                time.sleep(5)
                continue
            
            open_positions = {}
            with _global_positions_lock:
                for symbol, pos in _GLOBAL_DATA_STORE["positions"].items():
                    # ✅ BUG FIX: CLOSING pozisyonları dahil etme
                    current_status = pos.get("status", "OPEN")
                    if pos.get("side") == "LONG" and current_status in ("OPEN", "UPDATING_SL"):
                        open_positions[symbol] = pos.copy()
            
            if not open_positions:
                time.sleep(5)
                continue
            
            for symbol, pos in open_positions.items():
                # ✅ v10.12 FIX: Silinmiş pozisyonları işleme!
                with _deleted_positions_lock:
                    if symbol in _DELETED_POSITIONS:
                        continue  # Skip deleted positions
                
                try:
                    with _global_ws_data_lock:
                        ws_data = _GLOBAL_DATA_STORE["ws_data"].get(symbol)
                    
                    if ws_data and (time.time() - ws_data.get("last_update_time", 0)) < 60:  # v16: 10→60 sn
                        live_price = ws_data["live_price"]
                    else:
                        live_price = _fetch_live_price_rest(symbol)
                        if not live_price:
                            continue
                    
                    pos_to_close, pos_to_update_db = _evaluate_position_sl_tp(
                        symbol, live_price, source="REST-MONITOR"
                    )
                    
                    if pos_to_close:
                        db_save_position(symbol, pos_to_close, priority=True)
                        
                        _append_log_txt(f"🔒 ORDER SUBMITTED: {symbol} close order (REST monitor, status=CLOSING)")
                        
                        # ✅ P0 FIX #2: Use thread pool
                        _ORDER_EXECUTOR.submit(
                            _execute_sl_tp_order,
                            symbol, pos_to_close, pos_to_close['close_reason'], live_price
                        )
                    
                    elif pos_to_update_db:
                        # ✅ FIX #3b: SYNC write for UPDATING_SL (crash safety)
                        current_status = pos_to_update_db.get("status", "OPEN")
                        if current_status == "UPDATING_SL":
                            db_save_position(symbol, pos_to_update_db, priority=True)  # SYNC!
                        else:
                            db_save_position(symbol, pos_to_update_db, priority=False)  # ASYNC OK
                        
                        with _global_positions_lock:
                            pos_latest = _GLOBAL_DATA_STORE["positions"].get(symbol)
                            if pos_latest and pos_latest.get("status") == "UPDATING_SL":
                                # ✅ FORMAL VERIFICATION FIX-A: Use copy to avoid mutation
                                updated_pos = pos_latest.copy()
                                updated_pos["status"] = "OPEN"
                                _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
                    
                    # ✅ v53.51 YENİ: Smart Exit kontrolü (Monitor Thread'de - arka planda da çalışır)
                    try:
                        smart_exit_enabled = bot_settings.get("smart_exit_enabled", False)
                        smart_exit_auto = bot_settings.get("smart_exit_auto", False)
                        
                        if smart_exit_enabled and smart_exit_auto and not pos_to_close:
                            # KLINE cache'ten df al
                            with _KLINE_CACHE_LOCK:
                                cached_df = _KLINE_CACHE["data"].get(symbol)
                            
                            if cached_df is not None and len(cached_df) >= 50:
                                smart_exit_settings = {
                                    "rsi_climax": bot_settings.get("rsi_climax", 85),
                                    "rsi_danger": bot_settings.get("rsi_danger", 80),
                                    "rsi_warning": bot_settings.get("rsi_warning", 70),
                                    "bb_exit_pct": bot_settings.get("bb_exit_pct", 2.0),
                                    "volume_climax_mult": bot_settings.get("volume_climax_mult", 3.0),
                                    "volume_climax_auto": bot_settings.get("volume_climax_auto", False),
                                    "rsi_method": bot_settings.get("rsi_method", "sma")
                                }
                                
                                smart_exit_result = check_smart_exit(cached_df, pos, smart_exit_settings)
                                
                                if smart_exit_result.get("should_exit"):
                                    urgency = smart_exit_result.get("urgency", "")
                                    action = smart_exit_result.get("action", "")
                                    
                                    if urgency in ["CRITICAL", "HIGH"] and action == "HARD_EXIT":
                                        exit_type = smart_exit_result.get("exit_type", "SMART_EXIT")
                                        reasons = smart_exit_result.get("reasons", [])
                                        
                                        _append_log_txt(f"🎯 SMART EXIT (MONITOR): {symbol} {exit_type} tetiklendi! ({', '.join(reasons[:2])})")
                                        
                                        # Pozisyonu kapat
                                        pos_copy = pos.copy()
                                        pos_copy["status"] = "CLOSING"
                                        pos_copy["close_reason"] = f"SMART_EXIT_{exit_type}"
                                        
                                        # ✅ v91 FIX: FLAG_EXIT'in tetiklenmesini önle
                                        pos_to_close = pos_copy
                                        
                                        db_save_position(symbol, pos_copy, priority=True)
                                        
                                        _ORDER_EXECUTOR.submit(
                                            _execute_sl_tp_order,
                                            symbol, pos_copy, pos_copy['close_reason'], live_price
                                        )
                                        
                                        send_telegram(f"🎯 SMART EXIT (AUTO): {symbol}\n📊 {exit_type} ({urgency})\n💡 {', '.join(reasons[:2])}")
                    except Exception as e:
                        if random.randint(1, 100) == 1:
                            _append_log_txt(f"⚠️ Smart Exit monitor hatası: {e}")
                    
                    # ═══════════════════════════════════════════════════════════════════
                    # ✅ v91 YENİ: FLAG_EXIT kontrolü (30 saniyede bir)
                    # Mantık: BUY sinyali + filtreler kaybolunca çık
                    # ═══════════════════════════════════════════════════════════════════
                    try:
                        flag_exit_enabled = bot_settings.get("flag_exit_enabled", False)
                        
                        if flag_exit_enabled and not pos_to_close:
                            # 60 saniyede bir kontrol et (performans için)
                            flag_state = get_flag_exit_state(symbol)
                            last_check = flag_state.get("last_check_time", 0)
                            now_time = time.time()
                            
                            # ✅ v93 YENİ: min_hold_time kontrolü
                            # Backtest uyumlu: default 0 = aynı barda kontrol yapılır
                            min_hold_minutes = bot_settings.get("flag_min_hold", 0)  # Default 0 = hemen kontrol
                            
                            # Entry time: flag_state'ten veya pos'tan al
                            entry_time = flag_state.get("entry_time", 0)
                            if entry_time == 0:
                                entry_time = pos.get("opened_at", 0)  # Fallback: pozisyonun açılma zamanı
                            
                            # Entry time kontrolü
                            # ✅ v93 FIX: entry_time=0 ise eski pozisyon, FLAG_EXIT yapılmalı
                            if entry_time > 0:
                                hold_duration = (now_time - entry_time) / 60
                            else:
                                hold_duration = 9999  # Eski pozisyon, min_hold geçmiş kabul et
                            
                            if hold_duration < min_hold_minutes:
                                # Henüz min_hold süresi dolmadı, FLAG_EXIT kontrolü yapma
                                continue
                            
                            if now_time - last_check >= 60:
                                # State güncelle
                                with _global_settings_lock:
                                    if "flag_exit_state" not in _GLOBAL_DATA_STORE:
                                        _GLOBAL_DATA_STORE["flag_exit_state"] = {}
                                    if symbol not in _GLOBAL_DATA_STORE["flag_exit_state"]:
                                        _GLOBAL_DATA_STORE["flag_exit_state"][symbol] = {}
                                    _GLOBAL_DATA_STORE["flag_exit_state"][symbol]["last_check_time"] = now_time
                                
                                # Score Engine çağır
                                try:
                                    exchange_key = bot_settings.get("exchange", "binance")
                                    
                                    score_result = atlas_score_mtf(
                                        exchange=exchange_key,
                                        symbol=symbol,
                                        w15m=bot_settings.get("w_15m", 0.25),
                                        w1h=bot_settings.get("w_1h", 0.40),
                                        w4h=bot_settings.get("w_4h", 0.35),
                                        enter_base=bot_settings.get("score_enter", 50),
                                        exit_base=bot_settings.get("score_exit", 60),
                                        panic=bot_settings.get("panic_threshold", 45),
                                        hold_floor=bot_settings.get("hold_floor", 60),
                                        enter_rsi_15m_min=bot_settings.get("enter_rsi_15m_min", 35),
                                        enter_rsi_15m_max=bot_settings.get("enter_rsi_15m_max", 95),
                                        enter_rsi_1h_min=bot_settings.get("enter_rsi_1h_min", 65),
                                        enter_rsi_4h_min=bot_settings.get("enter_rsi_4h_min", 35)
                                    )
                                    
                                    # FLAG_EXIT ayarları
                                    flag_exit_settings = {
                                        "flag_exit_enabled": True,
                                        "enter_threshold": bot_settings.get("score_enter", 50),
                                        "rsi_15m_min": bot_settings.get("enter_rsi_15m_min", 35),
                                        "rsi_15m_max": bot_settings.get("enter_rsi_15m_max", 95),
                                        "rsi_1h_min": bot_settings.get("enter_rsi_1h_min", 65),
                                        "rsi_4h_min": bot_settings.get("enter_rsi_4h_min", 35),
                                        "macd_rising_filter": bot_settings.get("macd_rising_filter", True),  # ✅ v93 FIX: Entry ile uyumlu
                                        "div_lookback": 20,
                                        "div_threshold": bot_settings.get("divergence_threshold", 20) / 100,  # ✅ v93 FIX: UI ile uyumlu
                                        "div_block_enabled": bot_settings.get("div_block_enabled", True),  # ✅ v93 FIX: Entry ile uyumlu
                                        "stm_lookback": 7,
                                        "stm_threshold": bot_settings.get("stm_threshold", -1.0),  # ✅ v93 FIX: UI ile uyumlu
                                        "stm_block_enabled": bot_settings.get("stm_block_enabled", True)  # ✅ v93 FIX: Entry ile uyumlu
                                    }
                                    
                                    # ✅ v94 FIX: df_1h ve df_15m artık KULLANILMIYOR
                                    # Tüm veriler score_result'tan geliyor (Entry ile AYNI)
                                    # Bu sayede Entry ve FLAG_EXIT her zaman AYNI sonucu verir
                                    
                                    # FLAG_EXIT kontrolü
                                    flag_result = check_flag_exit(
                                        symbol=symbol,
                                        score_result=score_result,
                                        df_1h=None,  # ✅ v94: Kullanılmıyor
                                        df_15m=None,  # ✅ v94: Kullanılmıyor
                                        settings=flag_exit_settings
                                    )
                                    
                                    if flag_result.get("should_exit"):
                                        # GÜVENLİK: Son status kontrolü
                                        with _global_positions_lock:
                                            final_pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
                                            if not final_pos or final_pos.get("status") != "OPEN":
                                                continue
                                        
                                        urgency = flag_result.get("urgency", "NORMAL")
                                        reasons = flag_result.get("reasons", [])
                                        
                                        _append_log_txt(f"🚩 FLAG_EXIT: {symbol} tetiklendi! ({', '.join(reasons[:2])})")
                                        
                                        # Pozisyonu kapat
                                        pos_copy = pos.copy()
                                        pos_copy["status"] = "CLOSING"
                                        pos_copy["close_reason"] = "FLAG_EXIT"
                                        
                                        db_save_position(symbol, pos_copy, priority=True)
                                        
                                        _ORDER_EXECUTOR.submit(
                                            _execute_sl_tp_order,
                                            symbol, pos_copy, "FLAG_EXIT", live_price
                                        )
                                        
                                        clear_flag_exit_state(symbol)
                                        send_telegram(f"🚩 FLAG_EXIT: {symbol}\n📊 Urgency: {urgency}\n💡 {', '.join(reasons[:2])}")
                                
                                except Exception as score_err:
                                    if random.randint(1, 100) == 1:
                                        _append_log_txt(f"⚠️ FLAG_EXIT score hatası: {score_err}")
                    
                    except Exception as e:
                        if random.randint(1, 100) == 1:
                            _append_log_txt(f"⚠️ FLAG_EXIT monitor hatası: {e}")
                
                except Exception as e:
                    _append_log_txt(f"⚠️ {symbol} fiyat izleme hatası: {e}")
            
            # ✅ v10.52: LWM takiplerini güncelle (açık pozisyon olmasa bile!)
            if HAS_LWM_REENTRY:
                try:
                    lwm_mgr = get_lwm_manager()
                    if lwm_mgr.is_enabled():
                        lwm_tracking = lwm_mgr.get_all_tracking()
                        for lwm_symbol in list(lwm_tracking.keys()):
                            # Bu sembol için fiyat çek (açık pozisyonda değilse)
                            if lwm_symbol not in open_positions:
                                lwm_price = _fetch_live_price_rest(lwm_symbol)
                                if lwm_price:
                                    _update_lwm_tracking(lwm_symbol, lwm_price)
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM periyodik güncelleme hatası: {e}")
            
            time.sleep(5)
        
        except Exception as e:
            _append_log_txt(f"🔴 KRİTİK: Pozisyon izleme thread hatası: {e}")
            time.sleep(10)
    
    _append_log_txt("⛔ Pozisyon Fiyat İzleme Thread'i durduruldu")


def start_position_price_monitor():
    """Pozisyon fiyat izleme thread'ini başlatır."""
    # ✅ v10.18 FIX: State'i @st.cache_resource ile korunan dict'ten al
    with _POSITION_PRICE_MONITOR_STATE["lock"]:
        if _POSITION_PRICE_MONITOR_STATE["running"]:
            return  # Zaten çalışıyor
        
        _POSITION_PRICE_MONITOR_STATE["running"] = True
        _POSITION_PRICE_MONITOR_STATE["thread"] = threading.Thread(
            target=_monitor_position_prices_worker,
            daemon=True,
            name="PositionPriceMonitor"
        )
        _POSITION_PRICE_MONITOR_STATE["thread"].start()
        _append_log_txt("✅ Pozisyon Fiyat İzleme Thread'i başlatıldı")


def stop_position_price_monitor():
    """Pozisyon fiyat izleme thread'ini durdurur."""
    # ✅ v10.18 FIX: State'i @st.cache_resource ile korunan dict'ten al
    with _POSITION_PRICE_MONITOR_STATE["lock"]:
        if not _POSITION_PRICE_MONITOR_STATE["running"]:
            return
        
        _POSITION_PRICE_MONITOR_STATE["running"] = False
        
        if _POSITION_PRICE_MONITOR_STATE["thread"]:
            _POSITION_PRICE_MONITOR_STATE["thread"].join(timeout=10)
            _POSITION_PRICE_MONITOR_STATE["thread"] = None
        
        _append_log_txt("⛔ Pozisyon Fiyat İzleme Thread'i durduruldu")



# WS Sabitleri
_WS_WATCHDOG = {
    "thread": None, 
    "stop": False, 
    "retry_count": 0,
    "live_thread_object": None,
    "live_ws_app_object": None,
    "last_start_time": 0,
    "params_signature": "",
    "current_exchange": None,
    "current_watchlist": None,
    "current_interval": None,
}
_WS_WATCHDOG_LOCK = threading.Lock()  # ✅ v44 FIX: Global WS lock
# --- GEREKSİZ OLAN BU İKİ SATIR SİLİNDİ ---
_GLOBAL_WS_HOSTS = [
    "wss://stream.binance.com:9443",
    "wss://stream.binance.com:443",
]

def _ws_candidate_urls(exchange: str, watchlist: list, interval_str: str) -> list[str]:
    streams = [f"{sym.lower()}@kline_{interval_str}" for sym in watchlist]
    stream_path = "/stream?streams=" + "/".join(streams)

    urls = []
    if exchange == "Binance TR":
        # ✅ Use centralized API_CONFIG
        urls.append(get_api_url(exchange, "ws") + stream_path)

    for host in _GLOBAL_WS_HOSTS:
        urls.append(host + stream_path)

    seen = set(); uniq = []
    for u in urls:
        if u not in seen:
            uniq.append(u); seen.add(u)
    return uniq

def _ws_on_message(ws, message):
    try:
        data = json.loads(message)
        if "stream" in data and "data" in data and "k" in data["data"]:
            kline_data = data["data"]["k"]
            symbol = kline_data["s"].upper()
            live_price = D(kline_data["c"])
            current_time = time.time()

            # ✅ v51 HIZ OPT: Sembol bazlı throttling (500ms)
            # Her mesajı işlemek yerine, aynı sembol için 500ms bekle
            if not hasattr(_ws_on_message, '_last_process'):
                _ws_on_message._last_process = {}
            
            last_process = _ws_on_message._last_process.get(symbol, 0)
            should_process_sltp = (current_time - last_process) >= 0.5  # 500ms throttle
            
            with _global_ws_data_lock:
                # ✅ v9: Mesaj sayacı ekle (sağlık izleme)
                if "_ws_msg_count" not in _GLOBAL_DATA_STORE:
                    _GLOBAL_DATA_STORE["_ws_msg_count"] = 0
                    _GLOBAL_DATA_STORE["_ws_last_log_time"] = current_time
                    _GLOBAL_DATA_STORE["_ws_symbols_seen"] = set()
                
                _GLOBAL_DATA_STORE["_ws_msg_count"] += 1
                _GLOBAL_DATA_STORE["_ws_symbols_seen"].add(symbol)
                
                # ✅ v51 FIX: Nested lock kaldırıldı - sağlık logunu ayrı yap
                time_since_last_log = current_time - _GLOBAL_DATA_STORE.get("_ws_last_log_time", 0)
                should_log_health = time_since_last_log >= 300  # ✅ v8 FIX: 60sn → 300sn (UI donmasını önler)
                msg_count_snapshot = _GLOBAL_DATA_STORE["_ws_msg_count"]
                symbols_count_snapshot = len(_GLOBAL_DATA_STORE["_ws_symbols_seen"])
                
                if should_log_health:
                    _GLOBAL_DATA_STORE["_ws_msg_count"] = 0
                    _GLOBAL_DATA_STORE["_ws_last_log_time"] = current_time
                    _GLOBAL_DATA_STORE["_ws_symbols_seen"] = set()
                
                # Yeni data ekle
                _GLOBAL_DATA_STORE["ws_data"][symbol] = {
                    "live_price": live_price, "open_time": int(kline_data["t"]),
                    "high": D(kline_data["h"]), "low": D(kline_data["l"]),
                    "close": live_price, "volume": D(kline_data["v"]),
                    "last_update_time": current_time
                }
                
                # ✅ v51 HIZ OPT: Memory cleanup sadece 30sn'de bir
                if not hasattr(_ws_on_message, '_last_cleanup'):
                    _ws_on_message._last_cleanup = 0
                if current_time - _ws_on_message._last_cleanup > 30:
                    old_symbols = [
                        s for s, data in _GLOBAL_DATA_STORE["ws_data"].items()
                        if current_time - data.get("last_update_time", 0) > 60
                    ]
                    for s in old_symbols:
                        del _GLOBAL_DATA_STORE["ws_data"][s]
                    _ws_on_message._last_cleanup = current_time

            # ✅ v51 FIX: Sağlık logu lock dışında
            if should_log_health:
                msg_per_sec = msg_count_snapshot / time_since_last_log if time_since_last_log > 0 else 0
                _append_log_txt(f"📡 WS SAĞLIK: {msg_count_snapshot} mesaj / {time_since_last_log:.0f}sn ({msg_per_sec:.1f}/sn) | {symbols_count_snapshot} sembol aktif")

            # ✅ v51 HIZ OPT: Throttle edilmiş SL/TP kontrolü
            if should_process_sltp:
                _ws_on_message._last_process[symbol] = current_time
                try:
                    _WS_MESSAGE_PROCESSOR.submit(
                        _check_sl_tp_for_symbol,
                        symbol, 
                        live_price
                    )
                    
                    # ✅ v4 YENİ: LWM takiplerini WebSocket ile güncelle
                    if HAS_LWM_REENTRY:
                        _WS_MESSAGE_PROCESSOR.submit(
                            _update_lwm_tracking,
                            symbol,
                            live_price
                        )
                except Exception as submit_error:
                    pass  # ✅ v51: Log spam önle

    except json.JSONDecodeError as e:
        # DÜZELTME: Hatalı JSON'u logla, sessizce geçme.
        try:
            _append_log_txt(f"UYARI: WS JSON parse hatası: {e} | Gelen Mesaj (ilk 150 karakter): {message[:150]}...")
        except Exception:
            # ✅ CRITICAL: Log write failed (disk full, etc.) - don't crash WebSocket!
            pass  # Silently continue - WebSocket must stay alive
    except Exception as e:
        try:
            _append_log_txt(f"HATA: WS Mesaj işleme hatası: {e}")
        except Exception:
            # ✅ CRITICAL: Log write failed - don't crash WebSocket!
            pass  # Silently continue
def _ws_on_error(ws, error):
    _append_log_txt(f"HATA: WebSocket hatası: {error}")
    with _global_status_lock:
        _GLOBAL_DATA_STORE["status"]["ws_connected"] = False

def _ws_on_close(ws, close_status_code, close_msg):
    _append_log_txt(f"WS: Bağlantı kapandı. Kod: {close_status_code}, Msg: {close_msg}")
    with _global_status_lock:
        _GLOBAL_DATA_STORE["status"]["ws_connected"] = False

def _ws_on_open(ws):
    _append_log_txt("WS: Bağlantı açıldı ve abone olundu.")
    with _global_status_lock:
        _GLOBAL_DATA_STORE["status"]["ws_connected"] = True
        _WS_WATCHDOG["retry_count"] = 0 

# ============================================================================
# 🔒 CRITICAL FIX: STREAMLIT MULTI-SESSION SINGLETON
# ============================================================================
# Problem: st.session_state is per-tab → multiple tabs = duplicate threads!
# Solution: Use ONLY global _WS_WATCHDOG for thread management
# This ensures only ONE WebSocket thread runs regardless of browser tabs

def start_ws_thread(exchange: str, watchlist: list, interval_str: str):
    """
    ✅ v44 FIX: Global singleton WebSocket thread manager
    - Global lock ile race condition önleme
    - 60 saniye debounce
    - Tek thread garantisi
    """
    global _WS_WATCHDOG_LOCK
    
    # ✅ v44: Global lock ile tüm WS operasyonlarını kilitle
    if not _WS_WATCHDOG_LOCK.acquire(blocking=False):
        return  # Başka bir çağrı zaten WS işlemi yapıyor
    
    try:
        current_time = time.time()
        
        # ✅ v44 FIX: 20 saniye debounce (çok sık başlatma önleme)
        last_start_time = _WS_WATCHDOG.get("last_start_time", 0)
        if current_time - last_start_time < 20:
            # Aynı parametrelerle çalışıyorsa session state güncelle
            existing = _WS_WATCHDOG.get("live_thread_object")
            if existing and existing.is_alive():
                st.session_state['ws_thread'] = existing
                st.session_state['ws_app'] = _WS_WATCHDOG.get("live_ws_app_object")
                st.session_state['ws_connected'] = _GLOBAL_DATA_STORE["status"].get("ws_connected", False)
            return
        
        # Parameter signature
        watchlist_sorted = sorted(watchlist) if watchlist else []
        new_params = f"{exchange}_{interval_str}_{'_'.join(watchlist_sorted)}"
        old_params = _WS_WATCHDOG.get("params_signature", "")
        
        # Mevcut thread kontrolü
        existing_thread = _WS_WATCHDOG.get("live_thread_object")
        
        if existing_thread and existing_thread.is_alive():
            if old_params == new_params:
                # Aynı parametreler, sadece session state güncelle
                st.session_state['ws_thread'] = existing_thread
                st.session_state['ws_app'] = _WS_WATCHDOG.get("live_ws_app_object")
                st.session_state['ws_connected'] = _GLOBAL_DATA_STORE["status"].get("ws_connected", False)
                return
            else:
                # Parametreler değişti, eski thread'i kapat
                _append_log_txt(f"WS: Parametreler değişti, yeniden başlatılıyor...")
                _stop_ws_internal()
                time.sleep(3)  # Eski thread'in kapanması için bekle
        else:
            # Thread yok veya ölü, temizle
            _stop_ws_internal()
        
        if not watchlist:
            return
        
        # Timestamp güncelle
        _WS_WATCHDOG["last_start_time"] = current_time
        
        # Bağlantı dene
        candidates = _ws_candidate_urls(exchange, watchlist, interval_str)
        connected = False

        for ws_url in candidates:
            try:
                open_event = threading.Event()

                def _on_open(ws):
                    _ws_on_open(ws)
                    open_event.set()

                ws_app = websocket.WebSocketApp(
                    ws_url,
                    on_open=_on_open,
                    on_message=_ws_on_message,
                    on_error=_ws_on_error,
                    on_close=_ws_on_close
                )

                t = threading.Thread(
                    target=lambda: ws_app.run_forever(ping_interval=20, ping_timeout=10),
                    daemon=True
                )
                t.start()
                
                # Global state güncelle
                _WS_WATCHDOG["live_thread_object"] = t
                _WS_WATCHDOG["live_ws_app_object"] = ws_app
                _WS_WATCHDOG["params_signature"] = new_params
                
                # Session state güncelle (UI için)
                st.session_state['ws_thread'] = t
                st.session_state['ws_app'] = ws_app

                _append_log_txt(f"WS: Bağlanılıyor -> {ws_url}")
                if open_event.wait(timeout=6.0):
                    _append_log_txt(f"WS: Bağlantı başarılı -> {ws_url}")
                    connected = True
                    break
                else:
                    _append_log_txt(f"WS: Bağlantı timeout -> {ws_url}")
                    # ✅ v52 FIX: Timeout olan ws_app ve thread'i temizle (zombie thread önleme)
                    try:
                        if ws_app:
                            ws_app.close()
                    except:
                        pass
                    # Thread daemon olduğu için join'e gerek yok, ama referansları temizle
                    _WS_WATCHDOG["live_thread_object"] = None
                    _WS_WATCHDOG["live_ws_app_object"] = None
                    st.session_state['ws_app'] = None
                    st.session_state['ws_thread'] = None
                    with _global_status_lock:
                        _GLOBAL_DATA_STORE["status"]["ws_connected"] = False
                    continue
            except Exception as e:
                _append_log_txt(f"HATA: WS başarısız -> {ws_url} | {e}")

        if not connected:
            _append_log_txt("WS: Bağlanılamadı. REST fallback kullanılacak.")
            # ✅ v44 FIX: Başarısız bağlantı sonrası 120sn bekleme
            _WS_WATCHDOG["last_start_time"] = current_time + 100  # 20+100=120sn bekleme
        else:
            _start_ws_watchdog(exchange, watchlist, interval_str)
    
    finally:
        _WS_WATCHDOG_LOCK.release()


def _stop_ws_internal():
    """Internal WS stop - lock almadan çağrılır"""
    ws_app = _WS_WATCHDOG.get("live_ws_app_object")
    ws_thread = _WS_WATCHDOG.get("live_thread_object")
    
    try:
        if ws_app:
            ws_app.close()
    except:
        pass
    
    if ws_thread and ws_thread.is_alive():
        ws_thread.join(timeout=2.0)
    
    _WS_WATCHDOG["live_thread_object"] = None
    _WS_WATCHDOG["live_ws_app_object"] = None
    _WS_WATCHDOG["params_signature"] = ""
    
    st.session_state['ws_app'] = None
    st.session_state['ws_thread'] = None
    
    with _global_status_lock:
        _GLOBAL_DATA_STORE["status"]["ws_connected"] = False
    with _global_ws_data_lock:
        _GLOBAL_DATA_STORE["ws_data"] = {}


def stop_ws_thread():
    """
    ✅ v44 FIX: Public stop function - lock alarak çağırır
    """
    global _WS_WATCHDOG_LOCK
    with _WS_WATCHDOG_LOCK:
        _stop_ws_internal()


def stop_ws_completely():
    """
    ✅ v31 YENİ: WS ve Watchdog'u tamamen durdur (kullanıcı WS kapatınca)
    """
    # Önce watchdog'u durdur
    _WS_WATCHDOG["stop"] = True
    
    # Watchdog thread'ini bekle
    watchdog_thread = _WS_WATCHDOG.get("thread")
    if watchdog_thread and watchdog_thread.is_alive():
        watchdog_thread.join(timeout=2.0)
    _WS_WATCHDOG["thread"] = None
    
    # Sonra WS'i durdur
    stop_ws_thread()
    # --- YENİ EKLEME SONU ---



def _start_ws_watchdog(exchange: str, watchlist: list, interval_str: str):
    """
    ✅ v50 FIX: Lock ile korunan singleton watchdog
    """
    # ✅ v50: Lock ile race condition önleme
    if not hasattr(_start_ws_watchdog, '_lock'):
        _start_ws_watchdog._lock = threading.Lock()
    
    with _start_ws_watchdog._lock:
        # Parametreleri kaydet
        _WS_WATCHDOG["current_exchange"] = exchange
        _WS_WATCHDOG["current_watchlist"] = watchlist
        _WS_WATCHDOG["current_interval"] = interval_str
        
        # Zaten çalışan watchdog varsa yeni başlatma
        existing = _WS_WATCHDOG.get("thread")
        if existing and existing.is_alive():
            _WS_WATCHDOG["stop"] = False
            return
        
        _WS_WATCHDOG["stop"] = False
        _WS_WATCHDOG["retry_count"] = 0

        def _loop():
            _append_log_txt("WS: Watchdog başlatıldı.")
            while not _WS_WATCHDOG.get("stop", False):
                try:
                    time.sleep(30)
                    
                    if _WS_WATCHDOG.get("stop", False):
                        break

                    with _global_status_lock:
                        ok = _GLOBAL_DATA_STORE["status"].get("ws_connected", False)
                    
                    ws_thread = _WS_WATCHDOG.get("live_thread_object")
                    dead = (ws_thread is None) or (not ws_thread.is_alive())
                    
                    if (not ok) or dead:
                        _WS_WATCHDOG["retry_count"] += 1
                        retry_count = _WS_WATCHDOG["retry_count"]
                        
                        if retry_count > 3:
                            _append_log_txt(f"WS: Watchdog — 3 deneme başarısız, beklemeye geçiyor...")
                            time.sleep(120)
                            _WS_WATCHDOG["retry_count"] = 0
                            continue
                        
                        backoff_delay = min(30, retry_count * 10)
                        _append_log_txt(f"WS: Watchdog — yeniden bağlanıyor (Retry: {retry_count})...")
                        
                        if backoff_delay > 0:
                            time.sleep(backoff_delay)
                        
                        if _WS_WATCHDOG.get("stop", False):
                            break
                        
                        _WS_WATCHDOG["last_start_time"] = 0
                        
                        cur_exchange = _WS_WATCHDOG.get("current_exchange", exchange)
                        cur_watchlist = _WS_WATCHDOG.get("current_watchlist", watchlist)
                        cur_interval = _WS_WATCHDOG.get("current_interval", interval_str)
                        
                        start_ws_thread(cur_exchange, cur_watchlist, cur_interval)
                    else:
                        _WS_WATCHDOG["retry_count"] = 0

                except Exception as e:
                    _append_log_txt(f"WS: Watchdog hatası: {e}")
            _append_log_txt("WS: Watchdog durdu.")

        thr = threading.Thread(target=_loop, daemon=True)
        _WS_WATCHDOG["thread"] = thr
        thr.start()

# ---------------- Trading helpers ----------------
def base_asset_of(symbol: str) -> str:
    for q in ("USDT","TRY","BUSD","USDC","TUSD","FDUSD","EUR","BTC","ETH"):
        if symbol.endswith(q): return symbol.replace(q, "")
    return symbol[:-4]

def quote_asset_of(symbol: str) -> str:
    for q in ("USDT","TRY","BUSD","USDC","TUSD","FDUSD","EUR","BTC","ETH"):
        if symbol.endswith(q): return q
    return "USDT"

def _sign(secret:str, params:dict)->str:
    return hmac.new(secret.encode(), urlencode(params).encode(), hashlib.sha256).hexdigest()

# --- YENİ EKLENEN HELPER FONKSİYONLAR (RATE LIMIT İÇİN) ---
@binance_rate_limiter
def _api_post_order(exchange: str, api_key: str, params: dict) -> requests.Response:
    """Rate limit korumalı POST /api/v3/order çağrısı"""
    return http().post(
        f"{base_url(exchange)}/api/v3/order", 
        headers={"X-MBX-APIKEY": api_key}, 
        params=params, 
        timeout=9
    )

@binance_rate_limiter
def _api_get_order(exchange: str, api_key: str, params: dict) -> requests.Response:
    """Rate limit korumalı GET /api/v3/order çağrısı"""
    return http().get(
        f"{base_url(exchange)}/api/v3/order", 
        headers={"X-MBX-APIKEY": api_key}, 
        params=params, 
        timeout=8
    )
# --- YENİ EKLENEN HELPER FONKSİYONLAR SONU ---

# ============================================================================
# 🔒 FIX #2: ZOMBIE ORDER RECOVERY (Order Reconciliation)
# ============================================================================
# Problem: API timeout → order might have been executed but we don't know
# Solution: Verify order status with Binance after timeout
# This prevents double-spending (submitting same order twice)

def _verify_order_status(exchange: str, api_key: str, secret: str, symbol: str, client_order_id: str) -> Tuple[bool, Optional[str]]:
    """
    Verify if an order was executed despite timeout/error.
    
    Returns:
        (is_success, order_id): 
            - is_success: True if order exists and is active
            - order_id: Binance order ID if found
    """
    try:
        _append_log_txt(f"🔍 ZOMBIE CHECK: Verifying order status for {symbol} (clientOrderId: {client_order_id})")
        
        # Query by origClientOrderId
        params = {
            "symbol": symbol,
            "origClientOrderId": client_order_id,
            "timestamp": ts_ms(exchange)
        }
        params["signature"] = _sign(secret, params)
        
        # GET /api/v3/order
        r = _api_get_order(exchange, api_key, params)
        
        if r.status_code == 200:
            order_data = r.json()
            status = order_data.get("status")
            order_id = order_data.get("orderId")
            
            _append_log_txt(f"🔍 ZOMBIE CHECK: Order found! Status={status}, OrderId={order_id}")
            
            # If order exists and is not cancelled, consider it successful
            if status in ["NEW", "PARTIALLY_FILLED", "FILLED"]:
                _append_log_txt(f"✅ ZOMBIE RECOVERY: Order was actually executed! Status={status}")
                return True, str(order_id)
            else:
                _append_log_txt(f"⚠️ ZOMBIE CHECK: Order exists but status={status} (cancelled/rejected)")
                return False, None
        
        elif r.status_code == 400:
            # Order not found (-2013 error) - it really wasn't executed
            _append_log_txt(f"ℹ️ ZOMBIE CHECK: Order not found in Binance (truly failed)")
            return False, None
        
        else:
            _append_log_txt(f"⚠️ ZOMBIE CHECK: Verification failed with status {r.status_code}: {r.text[:200]}")
            return False, None
            
    except Exception as e:
        _append_log_txt(f"❌ ZOMBIE CHECK ERROR: Could not verify order status - {type(e).__name__}: {e}")
        return False, None

# --- YENİ EKLENEN HELPER FONKSİYONLAR SONU ---


@binance_rate_limiter # <-- EKLENDİ
def get_balance(exchange:str, api_key:str, secret:str, asset:str)->Optional[Decimal]:
    if not api_key or not secret: return None
    # ...
    # ✅ v10.38 FIX: DRY-RUN modunda 99999999 değeri tehlikeli!
    # Artık DRY-RUN kontrolü _execute_sl_tp_order'da yapılıyor.
    # Burada her zaman gerçek bakiyeyi çekmeye çalış.
    try:
        p={"timestamp": ts_ms(exchange), "recvWindow":10000}; p["signature"]=_sign(secret,p)
        r=http().get(f"{base_url(exchange)}/api/v3/account", headers={"X-MBX-APIKEY":api_key}, params=p, timeout=10)
        if not r.ok and is_ts_error(r):
            _sync_time(exchange, force=True); p={"timestamp": ts_ms(exchange), "recvWindow":10000}; p["signature"]=_sign(secret,p)
            r=http().get(f"{base_url(exchange)}/api/v3/account", headers={"X-MBX-APIKEY":api_key}, params=p, timeout=10)
        if not r.ok:
            _append_log_txt(f"UYARI: {asset} bakiye çekilemedi. API yanıt: {r.status_code} {r.text}"); return None
        for b in r.json().get("balances",[]):
            if b["asset"].upper()==asset.upper(): return D(b["free"])
    except Exception as e:
        _append_log_txt(f"UYARI: {asset} bakiye çekimi sırasında hata: {e}"); return None
    return D("0")

def round_step_dec(qty: Decimal, step: Decimal) -> Decimal:
    if step <= 0: return qty
    return (qty // step) * step

def clamp_qty_for_sell(base_free: D, est_qty: D, step: D, min_qty: D) -> D:
    q1 = min(base_free, est_qty) if est_qty>0 else base_free
    q_rounded = round_step_dec(q1, step)
    if q_rounded >= min_qty: return q_rounded
    if base_free >= min_qty:
        q_full_rounded = round_step_dec(base_free, step)
        if q_full_rounded >= min_qty: return q_full_rounded
    return D("0")

# ═══════════════════════════════════════════════════════════════════════════════
# ✅ v76.1 YENİ: DİNAMİK KAYMA EŞİĞİ (DYNAMIC SLIPPAGE THRESHOLD)
# ═══════════════════════════════════════════════════════════════════════════════
# Kayma engelleme eşiği aşıldığında, 5sn bekleyip daha yüksek eşikle tekrar dener.
# Backtest'te +185% vs +5% (%0.05 sabit) sonucu ile kanıtlanmış.
# ═══════════════════════════════════════════════════════════════════════════════

# Global retry lock (sembol bazlı çakışma önleme)
_DYNAMIC_SLIP_RETRY_LOCK = {}
_DYNAMIC_SLIP_RETRY_LOCK_MUTEX = threading.Lock()

def _get_dynamic_slip_thresholds(base_thr_pct: float = 0.05) -> list:
    """
    Dinamik eşik seviyeleri: base → 2x → 3x → 4x
    Örnek: 0.05 → [0.05, 0.10, 0.15, 0.20]
    """
    return [base_thr_pct * mult for mult in [1.0, 2.0, 3.0, 4.0]]

def _check_slip_at_level(side: str, live_px: Decimal, ref_px: Decimal, thr_pct: float) -> tuple:
    """
    Belirli bir eşik seviyesinde kayma kontrolü yap.
    Returns: (passed: bool, slip_pct: float)
    """
    if ref_px <= 0:
        return True, 0.0
    
    thr = D(str(thr_pct)) / D("100")
    
    if side == "BUY":
        slip = (live_px - ref_px) / ref_px
    else:
        slip = (ref_px - live_px) / ref_px
    
    slip_pct = float(slip * D("100"))
    passed = slip <= thr
    
    return passed, slip_pct

def dynamic_slip_retry_order(
    exchange: str, api_key: str, secret: str, symbol: str, side: str,
    quote_or_notional: Decimal, ref_px: Decimal,
    base_slip_thr_pct: float = 0.05,
    retry_delay_sec: float = 5.0,
    enabled: bool = True,
    force_live: bool = False,
    client_order_id: str = None,
    bot_settings: dict = None
) -> Tuple[Optional[str], Optional[dict], dict]:
    """
    Dinamik kayma eşiği ile emir gönderme.
    
    Eşik seviyeleri: %0.05 → %0.10 → %0.15 → %0.20
    Her seviyede kayma kontrolü, geçemezse 5sn bekle ve sonraki seviye.
    
    Returns: (note, log_row, retry_stats)
    
    retry_stats örneği:
    {
        "enabled": True,
        "attempts": 3,
        "passed_level": 2,
        "final_slip_pct": 0.08,
        "reason": "L2_passed"
    }
    """
    retry_stats = {
        "enabled": enabled,
        "attempts": 0,
        "passed_level": 0,
        "final_slip_pct": 0.0,
        "reason": ""
    }
    
    # Dinamik eşik kapalıysa direkt eski mantık
    if not enabled:
        note, log_row = place_market_order_and_wait(
            exchange, api_key, secret, symbol, side,
            quote_or_notional, ref_px,
            slip_block_thr=D(str(base_slip_thr_pct)) / D("100"),
            force_live=force_live,
            client_order_id=client_order_id
        )
        retry_stats["reason"] = "disabled"
        return note, log_row, retry_stats
    
    # 1. LOCK KONTROLÜ - Aynı sembol için çoklu retry önleme
    with _DYNAMIC_SLIP_RETRY_LOCK_MUTEX:
        if _DYNAMIC_SLIP_RETRY_LOCK.get(symbol, False):
            _append_log_txt(f"⚠️ DYNAMIC_SLIP: {symbol} zaten retry yapılıyor, atlandı")
            retry_stats["reason"] = "retry_in_progress"
            return None, None, retry_stats
        _DYNAMIC_SLIP_RETRY_LOCK[symbol] = True
    
    try:
        thresholds = _get_dynamic_slip_thresholds(base_slip_thr_pct)
        
        for level, thr_pct in enumerate(thresholds, 1):
            retry_stats["attempts"] = level
            
            # 2. POZİSYON KONTROLÜ - Her denemede!
            # ✅ v76.1 FIX: RESERVING ve PENDING_BUY gerçek pozisyon DEĞİL, atla
            with _global_positions_lock:
                pos = _GLOBAL_DATA_STORE.get("positions", {}).get(symbol)
                if pos and pos.get("status") not in [None, "RESERVING", "PENDING_BUY"]:
                    _append_log_txt(f"⚠️ DYNAMIC_SLIP: {symbol} pozisyon zaten var (status={pos.get('status')}), retry iptal")
                    retry_stats["reason"] = "position_exists"
                    return None, None, retry_stats
            
            # 3. CANLI FİYAT AL (WebSocket öncelikli)
            live_px = D("0")
            try:
                with _global_ws_data_lock:
                    ws_data = _GLOBAL_DATA_STORE.get("ws_data", {}).get(symbol)
                if ws_data and (time.time() - ws_data.get("last_update_time", 0)) < 60:
                    live_px = D(str(ws_data["live_price"]))
            except:
                pass
            
            if live_px <= 0:
                last = fetch_last_price(exchange, symbol)
                if last:
                    live_px = D(str(last))
            
            if live_px <= 0:
                retry_stats["reason"] = "no_price"
                return None, None, retry_stats
            
            # 4. KAYMA KONTROLÜ
            passed, slip_pct = _check_slip_at_level(side, live_px, D(str(ref_px)), thr_pct)
            retry_stats["final_slip_pct"] = slip_pct
            
            if passed:
                # UYGUN - Emir gönder
                retry_stats["passed_level"] = level
                retry_stats["reason"] = f"L{level}_passed"
                
                _append_log_txt(f"✅ DYNAMIC_SLIP: {symbol} L{level} geçti | Kayma: %{slip_pct:.3f} ≤ %{thr_pct:.2f}")
                
                # Emir gönder (artık slip_block_thr=None çünkü zaten kontrol ettik)
                note, log_row = place_market_order_and_wait(
                    exchange, api_key, secret, symbol, side,
                    quote_or_notional, ref_px,
                    slip_block_thr=None,  # Kontrolü zaten yaptık
                    force_live=force_live,
                    client_order_id=client_order_id
                )
                
                return note, log_row, retry_stats
            
            # 5. SON SEVİYE DEĞİLSE BEKLE
            if level < len(thresholds):
                _append_log_txt(f"🔄 DYNAMIC_SLIP: {symbol} L{level} aşıldı (%{slip_pct:.3f} > %{thr_pct:.2f}), {retry_delay_sec}sn bekleniyor...")
                time.sleep(retry_delay_sec)
        
        # Tüm seviyeler başarısız
        retry_stats["reason"] = "all_levels_failed"
        _append_log_txt(f"❌ DYNAMIC_SLIP: {symbol} tüm seviyeler aşıldı (%{slip_pct:.3f}), emir engellendi")
        
        # Hata log'u oluştur
        log_row = {
            "ok": "🔴",
            "ts_tr": now_tr_str(),
            "ts_utc": pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            "exchange": exchange,
            "symbol": symbol,
            "side": side,
            "status": "SLIP_BLOCKED",
            "executed_qty": "0",
            "cumm_quote": "0",
            "avg_price": "0",
            "ref_price": str(ref_px),
            "slippage_pct": f"{slip_pct:.3f}",
            "order_id": "-",
            "note": f"Dinamik kayma eşiği: 4 seviye de aşıldı (%{slip_pct:.3f} > %{thresholds[-1]:.2f})",
            "client_order_id": client_order_id or "-"
        }
        _append_trade_log(log_row)
        
        return log_row["note"], log_row, retry_stats
    
    finally:
        # 6. LOCK'U MUTLAKA SERBEST BIRAK
        with _DYNAMIC_SLIP_RETRY_LOCK_MUTEX:
            _DYNAMIC_SLIP_RETRY_LOCK[symbol] = False

def _slip_exceeded(side:str, live:Decimal, ref:Decimal, thr:Decimal, **kwargs)->bool:
    if ref <= 0: return False
    if side == "BUY": return ((live - ref) / ref) > thr
    else: return ((ref - live) / ref) > thr

def place_market_order_and_wait(exchange:str, api_key:str, secret:str, symbol:str, side:str,
                                quote_or_notional:Decimal, ref_px:Optional[Decimal]=None,
                                slip_block_thr:Optional[Decimal]=None,
                                force_live: bool = False,
                                client_order_id: Optional[str] = None
                                )->Tuple[Optional[str], Optional[dict]]:
    # ✅ v8 FIX: WebSocket öncelikli fiyat alma (kayma azaltma)
    live_px = D("0")
    price_source = "NONE"
    
    # 1. Önce WebSocket'ten dene
    try:
        with _global_ws_data_lock:
            ws_data = _GLOBAL_DATA_STORE.get("ws_data", {}).get(symbol)
        if ws_data and (time.time() - ws_data.get("last_update_time", 0)) < 60:  # v16: 5→60 sn (UI refresh 60sn)
            live_px = D(str(ws_data["live_price"]))
            price_source = "WS"
    except:
        pass
    
    # 2. WebSocket yoksa REST API'ye fallback
    if live_px <= 0:
        last=D(str(fetch_last_price(exchange, symbol))) if fetch_last_price(exchange, symbol) is not None else D("0")
        avg=fetch_avg_price(exchange, symbol)
        live_px = last if avg is None else max(last, D(str(avg)))
        price_source = "REST"
    
    ref = D(str(ref_px)) if ref_px else D("0")
    
    client_order_id = client_order_id or _generate_client_order_id(symbol)
    
    if not api_key or not secret:
        note = "API Anahtarı veya Secret Key eksik. İşlem engellendi."
        log_row = {"ok":"🔴","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                   "exchange":exchange,"symbol":symbol,"side":side,"status":"ERROR","executed_qty":"0",
                   "cumm_quote":"0","avg_price":"0","ref_price":str(ref),"slippage_pct":"-","order_id":"-","note":note, "client_order_id": client_order_id}
        _append_trade_log(log_row); return note, log_row
    if live_px <= 0:
        note = f"{symbol} canlı fiyat çekilemedi. İşlem engellendi."
        log_row = {"ok":"🔴","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                   "exchange":exchange,"symbol":symbol,"side":side,"status":"ERROR","executed_qty":"0",
                   "cumm_quote":"0","avg_price":"0","ref_price":str(ref),"slippage_pct":"-","order_id":"-","note":note, "client_order_id": client_order_id}
        _append_trade_log(log_row); return note, log_row

    with _global_settings_lock:
        dry_run_state = _GLOBAL_DATA_STORE.get("settings", {}).get("dry_run", True)
    if force_live: dry_run_state = False
    
    
    if slip_block_thr is not None and ref > 0:
        if _slip_exceeded(side, live_px, ref, slip_block_thr):
            slip_val = (((live_px-ref)/ref) if side=='BUY' else ((ref-live_px)/ref))
            note = (f"Kayma yüksek: {symbol} {side} | Live:{live_px}({price_source}) Ref:{ref} | %{(slip_val)*D('100'):.3f} > eşik %{slip_block_thr*D('100'):.2f} — EMİR ENGELLENDİ.")
            log_row = {"ok":"🔴","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                       "exchange":exchange,"symbol":symbol,"side":side,"status":"ERROR", "executed_qty":"0",
                       "cumm_quote":"0","avg_price":"0", "ref_price":str(ref),"slippage_pct":f"{(slip_val)*D('100'):.3f}", "order_id":"-","note":note, "client_order_id": client_order_id}
            _append_trade_log(log_row)
            return note, log_row
    
    # ... (place_market_order_and_wait fonksiyonu içi) ...

    # BU BLOK DOĞRU VE KALMALI (Satır ~882)
    try:
        step, min_qty, _, min_notional = get_symbol_filters(exchange, symbol)
    except Exception:
        note = f"Sembol filtreleri çekilemedi. İşlem engellendi."
        log_row = {"ok":"🔴","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                   "exchange":exchange,"symbol":symbol,"side":side,"status":"ERROR","executed_qty":"0",
                   "cumm_quote":"0","avg_price":"0","ref_price":str(ref),"slippage_pct":"-","order_id":"-","note":note, "client_order_id": client_order_id}
        _append_trade_log(log_row)
        return note, log_row
    
    # --- SİLİNMİŞ BLOK ---
    # (Satır ~891-898 arası buradan kaldırıldı)
    # --- SİLİNMİŞ BLOK ---

    order_id = None; status="DRY-RUN"; exec_qty=D("0"); cumm_q=D("0"); avg_price=D("0")
    if side == "SELL":
        # ... (kod devam ediyor) ...
        base = base_asset_of(symbol); base_free = get_balance(exchange, api_key, secret, base)
        if base_free is None:
            note = f'{base} bakiye çekilemedi (API/Key hatası). SELL atlandı.'
            log_row = {'ok':'🟡','ts_tr':now_tr_str(),'ts_utc':pd.Timestamp.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
                       'exchange':exchange,'symbol':symbol,'side':side,'status':'SKIP','note':note, "client_order_id": client_order_id}
            _append_trade_log(log_row); return note, log_row
        if base_free <= 0:
            note='Base bakiye 0. SELL atlandı.'
            log_row = {'ok':'🟡','ts_tr':now_tr_str(),'ts_utc':pd.Timestamp.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
                       'exchange':exchange,'symbol':symbol,'side':side,'status':'SKIP','note':note, "client_order_id": client_order_id}
            _append_trade_log(log_row); return note, log_row
            
        # --- DÜZELTME BAŞLANGICI (Kritik Mantık Hatası) ---
        # 'quote_or_notional' > 0 ise, bunu satılacak BASE miktarı olarak kabul et (örn: pos['qty']).
        # 'quote_or_notional' == 0 ise, "tümünü sat" (manuel) modu olarak kabul et.
        if quote_or_notional > 0:
            base_qty_est = quote_or_notional
        else:
            base_qty_est = base_free # Sadece 0 gelirse (manuel "Tümünü Sat") tüm bakiyeyi sat
        # --- DÜZELTME SONU ---
            
        base_qty = clamp_qty_for_sell(base_free, base_qty_est, step, min_qty)
        if base_qty < min_qty:
            note=f"Base bakiye yetersiz veya min qty şartı (minQty: {min_qty}) karşılanmadı. Elde: {base_qty}. SELL atlandı."
            log_row = {"ok":"🟡","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                       "exchange":exchange,"symbol":symbol,"side":side,"status":"SKIP","note":note, "client_order_id": client_order_id}
            _append_trade_log(log_row); return note, log_row
        if min_notional and base_qty*live_px < min_notional:
            note=f"Min notional şartı ({min_notional}) karşılanmadı. Tahmini Notional: {base_qty*live_px:.6f}. SELL atlandı."
            log_row = {"ok":"🟡","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                       "exchange":exchange,"symbol":symbol,"side":side,"status":"SKIP","note":note, "client_order_id": client_order_id}
            _append_trade_log(log_row); return note, log_row
        if not dry_run_state:
            # ✅ v10.15 FIX: 0.999 çarpanını kaldır - dust bırakıyordu
            # Binance LOT_SIZE kontrolü yapacak, biz sadece stepSize'a yuvarlayalım
            final_qty = round_step_dec(base_qty, step)
            if final_qty < min_qty or (min_notional and final_qty*live_px < min_notional):
                 note=f"Son yuvarlama sonrası Min Şartlar karşılanmadı. Base Qty: {final_qty}. SELL atlandı."
                 log_row = {"ok":"🟡","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                            "exchange":exchange,"symbol":symbol,"side":side,"status":"SKIP","note":note, "client_order_id": client_order_id}
                 _append_trade_log(log_row); return note, log_row
            
            p={"symbol":symbol,"side":"SELL","type":"MARKET","quantity":f"{final_qty}", "timestamp": ts_ms(exchange),"recvWindow":10000, 
               "newClientOrderId": client_order_id}
            p["signature"]=_sign(secret,p); r = _api_post_order(exchange, api_key, p)
            if not r.ok and is_ts_error(r):
                _sync_time(exchange, force=True); p["timestamp"]=ts_ms(exchange); p["signature"]=_sign(secret,p)
                r = _api_post_order(exchange, api_key, p)
            if not r.ok:
                # ✅ FIX #2: ZOMBIE ORDER RECOVERY
                # Check if this is a timeout/server error
                is_timeout_or_server_error = (
                    r.status_code >= 500 or  # 5xx server errors
                    "timeout" in str(r.text).lower() or
                    "timed out" in str(r.text).lower()
                )
                
                if is_timeout_or_server_error:
                    _append_log_txt(f"⚠️ TIMEOUT/SERVER ERROR ({symbol}): Checking if order was executed...")
                    
                    # Verify if order actually went through
                    is_success, verified_order_id = _verify_order_status(
                        exchange, api_key, secret, symbol, client_order_id
                    )
                    
                    if is_success:
                        # ✅ Order was executed despite timeout!
                        _append_log_txt(f"✅ ZOMBIE RECOVERY SUCCESS: Order {verified_order_id} was executed!")
                        order_id = verified_order_id
                        # Continue to order tracking (don't return)
                    else:
                        # Order truly failed
                        note=f"SELL Order API Hata (verified failed): {r.status_code}: {r.text}"
                        log_row = {"ok":"🔴","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                                   "exchange":exchange,"symbol":symbol,"side":side,"status":"API_ERROR","note":note, "client_order_id": client_order_id}
                        _append_trade_log(log_row); return note, log_row
                else:
                    # Not a timeout - regular error
                    note=f"SELL Order API Hata: {r.status_code}: {r.text}"
                    log_row = {"ok":"🔴","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                               "exchange":exchange,"symbol":symbol,"side":side,"status":"API_ERROR","note":note, "client_order_id": client_order_id}
                    _append_trade_log(log_row); return note, log_row
            else:
                # Success - get order ID from response
                order_id=r.json()["orderId"]
        else: order_id=-1
    else: # (Bu else bloğu side == "BUY" anlamına gelir)
            quote = quote_asset_of(symbol); quote_free = get_balance(exchange, api_key, secret, quote); desire = D(str(quote_or_notional))
            if quote_free is None:
                note=f'{quote} bakiye çekilemedi (API/Key hatası). BUY atlandı.'
                log_row = {'ok':'🟡','ts_tr':now_tr_str(),'ts_utc':pd.Timestamp.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
                           'exchange':exchange,'symbol':symbol,'side':side,'status':'SKIP','note':note, "client_order_id": client_order_id}
                _append_trade_log(log_row)
                return note, log_row
            
            # --- DÜZELTME BURADA ---
            # Bu bloklar 'else' (BUY) bloğunun içine taşındı.
            
            # Yorum satırı da hatalı, 'if' bloğunun dışı değil, 'else' bloğunun içi olmalı.
            # ✅ DOĞRU: Girinti düzeltildi, artık if bloğunun dışında. (Bu yorum satırı da artık yanıltıcı)
            max_afford = quote_free * D('0.998')  # ✅ v10.18: Komisyon payı (%0.2) bırak 
            if desire > max_afford: desire = max_afford
            if desire < min_notional or desire <= 0:
                note=f'Quote bakiye yetersiz: min notional {min_notional} gerekli; elde {desire:.8f}. BUY atlandı.'
                log_row = {'ok':'🟡','ts_tr':now_tr_str(),'ts_utc':pd.Timestamp.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
                           'exchange':exchange,"symbol":symbol,"side":side,"status":"SKIP","note":note, "client_order_id": client_order_id}
                _append_trade_log(log_row); return note, log_row
            # --- DÜZELTME SONU ---
            
            def post_quote():
                p={"symbol":symbol,"side":"BUY","type":"MARKET","quoteOrderQty":f"{desire:.8f}", "timestamp": ts_ms(exchange), "recvWindow":10000,
               "newClientOrderId": client_order_id}
                p["signature"]=_sign(secret,p); return _api_post_order(exchange, api_key, p)
            if not dry_run_state:
                r=post_quote()
                if not r.ok and is_ts_error(r): _sync_time(exchange, force=True); r=post_quote()
                if r.ok: order_id=r.json()["orderId"]
                else:
                    base_qty = round_step_dec(desire/live_px, step) if live_px>0 else D("00")
                    if base_qty < min_qty or (min_notional and (base_qty*live_px) < min_notional):
                        note=f"Min şartlar karşılanmadı (qty:{min_qty}, notional:{min_notional}). BUY atlandı. API Hatası: {r.text[:50]}"
                        log_row = {"ok":"🔴","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                               "exchange":exchange,"symbol":symbol,"side":"BUY","status":"API_ERROR","note":note, "client_order_id": client_order_id}
                        _append_trade_log(log_row); return note, log_row
                    p2={"symbol":symbol,"side":"BUY","type":"MARKET","quantity":f"{base_qty}", "timestamp": ts_ms(exchange), "recvWindow":10000,
                        "newClientOrderId": client_order_id}
                    p2["signature"]=_sign(secret,p2); r2 = _api_post_order(exchange, api_key, p2)
                    if not r2.ok and is_ts_error(r2):
                        _sync_time(exchange, force=True); p2["timestamp"]=ts_ms(exchange); p2["signature"]=_sign(secret,p2)
                        r2 = _api_post_order(exchange, api_key, p2)
                    if not r2.ok:
                        note=f"BUY Order (Quantity Fallback) API Hata: {r2.status_code}: {r2.text}"
                        log_row = {"ok":"🔴","ts_tr":now_tr_str(),"ts_utc":pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                               "exchange":exchange,"symbol":symbol,"side":"BUY","status":"API_ERROR","note":note, "client_order_id": client_order_id}
                        _append_trade_log(log_row); return note, log_row
                    order_id=r2.json()["orderId"]
            else: order_id=-1

    deadline=time.time()+18.0
    if not dry_run_state:
        while time.time()<deadline:
            try:
                qp={"symbol":symbol,"orderId":order_id,"timestamp":ts_ms(exchange),"recvWindow":10000}
                qp["signature"]=_sign(secret, qp)
                qr = _api_get_order(exchange, api_key, qp)
                if not qr.ok and is_ts_error(qr):
                    _sync_time(exchange, force=True); qp["timestamp"]=ts_ms(exchange); qp["signature"]=_sign(secret,qp)
                    qr = _api_get_order(exchange, api_key, qp)
                if qr.ok:
                    j=qr.json(); status=j.get("status","UNKNOWN")
                    exec_qty=D(str(j.get("executedQty","0"))); cumm_q=D(str(j.get("cummulativeQuoteQty","0")))
                    if exec_qty > 0: avg_price = (cumm_q/exec_qty)
                    if status in ("FILLED","PARTIALLY_FILLED","CANCELED","EXPIRED"): break
            except Exception as e:
                # KRİTİK DÜZELTME: Hatayı ASLA sessizce yutma.
                _append_log_txt(f"HATA: {symbol} emir durumu sorgulanamadı (Order ID: {order_id}) - {type(e).__name__}: {e}")
                # Hata durumunda CPU'yu yakmamak için yine de bekle
            time.sleep(0.4)
    else:
        status="DRY-RUN"
        if side=="BUY":
            cumm_q = D(str(quote_or_notional))
            step, min_qty, _, _ = get_symbol_filters(exchange, symbol)
            exec_qty = round_step_dec(cumm_q/live_px, step); avg_price = live_px
        else:
            step, min_qty, _, _ = get_symbol_filters(exchange, symbol)
            base_free = get_balance(exchange, api_key, secret, base_asset_of(symbol))
            
            # --- DÜZELTME (Dry-Run için) ---
            if quote_or_notional > 0:
                est_qty = quote_or_notional
            else:
                est_qty = base_free
            # --- DÜZELTME SONU ---

            exec_qty = clamp_qty_for_sell(base_free, est_qty, step, min_qty)
            avg_price = live_px; cumm_q = exec_qty * avg_price

    slp_pct=D("0")
    if ref>0 and avg_price>0:
        slp = (avg_price-ref)/ref if side=="BUY" else (ref-avg_price)/ref
        slp_pct = slp * D("100")

    # ✅ v10.38 FIX: DRY-RUN işlemlerini başarılı olarak işaretleme!
    # DRY-RUN modunda pozisyon kapatılmamalı
    row={
        "ok":"🟢" if status in ("FILLED","PARTIALLY_FILLED") else ("⚪" if status == "DRY-RUN" else "🔴"), 
        "ts_tr": now_tr_str(),
        "ts_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"),
        "exchange":exchange,"symbol":symbol,"side":side,"status":status, "executed_qty":f"{exec_qty}",
        "cumm_quote":f"{cumm_q}", "avg_price":f"{avg_price}","ref_price":f"{ref}",
        "slippage_pct":f"{slp_pct:.4f}", "order_id":str(order_id),"note":("dryrun" if dry_run_state else ""),
        "client_order_id": client_order_id
    }
    _append_trade_log(row); return None, row

def signal_ref_price(df: pd.DataFrame, idx: pd.Timestamp, sig: str) -> Decimal:
    row=df.loc[idx]
    if not pd.isna(row.get("pivot_price", np.nan)): return D(str(row["pivot_price"]))
    return D(str(row["low" if sig=="BUY" else "high"]))


# ---------------- Telegram & Webhook Helpers (v5.0 - Global Store) ----------------
# ✅ FIX 7: TELEGRAM RATE LIMITER
# Prevents "429 Too Many Requests" during high volatility
from collections import deque
_telegram_timestamps = deque(maxlen=20)  # Max 20 messages per minute
_telegram_rate_lock = threading.Lock()

def send_telegram(message: str, is_test: bool = False):
    with _global_settings_lock:
        bot_settings = _GLOBAL_DATA_STORE.get("settings", {})

    if not bot_settings.get("enable_telegram_checkbox", False) and not is_test: return
    token = bot_settings.get("telegram_token_input")
    chat_id = bot_settings.get("telegram_chat_id_input")

    if is_test:
        token = st.session_state.get("telegram_token_input")
        chat_id = st.session_state.get("telegram_chat_id_input")

    if not token or not chat_id: return

    # ✅ Rate limit check: max 20 messages/minute
    with _telegram_rate_lock:
        now = time.time()
        if len(_telegram_timestamps) == 20:
            oldest = _telegram_timestamps[0]
            if now - oldest < 60:
                # Too fast! Drop message
                _append_log_txt(f"⚠️ Telegram rate limit (20/min), message dropped: {message[:50]}...")
                return False
        
        _telegram_timestamps.append(now)

    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {"chat_id": chat_id, "text": message, "parse_mode": "Markdown"}
        response = http().post(url, data=payload, timeout=5)
        
        # ✅ FIX #12: Enhanced Telegram Rate Limit Handling
        if response.status_code == 429:
            _append_log_txt("⚠️ Telegram Rate Limit (429 Too Many Requests) - message dropped")
            return False
        
        if not response.ok: 
            _append_log_txt(f"Telegram API hatası ({response.status_code}): {response.text[:100]}")
        
        return response.ok
    except Exception as e: 
        _append_log_txt(f"Telegram gönderme hatası: {e}")
        return False

def send_webhook(alert_data: dict):
    with _global_settings_lock:
        bot_settings = _GLOBAL_DATA_STORE.get("settings", {})
    webhook_url = bot_settings.get("webhook_url")

    if not webhook_url: return
    try: http().post(webhook_url, json=alert_data, timeout=5)
    except Exception as e: _append_log_txt(f"Webhook hatası: {e}")


# ---------------- AI: Feature Engineering & Prediction ----------------
def _rsi(series: pd.Series, length: int = 14, method: str = "ema") -> pd.Series:
    """
    RSI hesaplama - Farklı yöntemler destekler
    
    Args:
        series: Fiyat serisi
        length: RSI periyodu (default: 14)
        method: "wilder" (TradingView uyumlu), "ema" (span tabanlı), "sma"
    
    Returns:
        RSI serisi (0-100)
    """
    delta = series.diff()
    
    # Pozitif ve Negatif farkları ayır
    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)
    
    if method == "wilder":
        # Wilder Smoothing (RMA) = EMA(alpha=1/length)
        # TradingView ve çoğu profesyonel platform bunu kullanır
        alpha = 1.0 / length
        ma_up = up.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
        ma_down = down.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
    elif method == "ema":
        # EMA tabanlı (span=length) - Bazı platformlar bunu kullanır
        ma_up = up.ewm(span=length, adjust=False).mean()
        ma_down = down.ewm(span=length, adjust=False).mean()
    else:  # sma
        # SMA tabanlı - En basit yöntem
        ma_up = up.rolling(window=length).mean()
        ma_down = down.rolling(window=length).mean()
    
    rs = ma_up / (ma_down + 1e-12)
    return 100.0 - (100.0 / (1.0 + rs))

def _atr(df: pd.DataFrame, length: int = 14) -> pd.Series:
    hl = df["high"] - df["low"]; hc = (df["high"] - df["close"].shift(1)).abs()
    lc = (df["low"] - df["close"].shift(1)).abs(); tr = pd.concat([hl, hc, lc], axis=1).max(axis=1)
    return tr.ewm(alpha=1/length, adjust=False).mean()

# ═══════════════════════════════════════════════════════════════════════════
# ✅ v88 YENİ: DMI/ADX Hesaplama (ta kütüphanesi bağımlılığı kaldırıldı)
# ═══════════════════════════════════════════════════════════════════════════
def _dmi_adx(df: pd.DataFrame, length: int = 14) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    DMI (Directional Movement Index) ve ADX (Average Directional Index) hesapla.
    
    ta.trend.ADXIndicator ile aynı sonucu verir (fark < 0.0001).
    
    Args:
        df: OHLCV DataFrame
        length: Periyot (default: 14)
    
    Returns:
        Tuple[pd.Series, pd.Series, pd.Series]: (DI+, DI-, ADX)
    """
    high = df["high"].astype(float)
    low = df["low"].astype(float)
    close = df["close"].astype(float)
    
    # True Range
    tr = pd.concat([
        high - low,
        (high - close.shift(1)).abs(),
        (low - close.shift(1)).abs()
    ], axis=1).max(axis=1)
    
    # Directional Movement
    plus_dm = high.diff().where((high.diff() > -low.diff()) & (high.diff() > 0), 0)
    minus_dm = (-low.diff()).where((-low.diff() > high.diff()) & (-low.diff() > 0), 0)
    
    # Smoothed values (Wilder's smoothing = EMA with alpha=1/length)
    alpha = 1.0 / length
    atr_s = tr.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
    plus_di = 100 * plus_dm.ewm(alpha=alpha, min_periods=length, adjust=False).mean() / (atr_s + 1e-12)
    minus_di = 100 * minus_dm.ewm(alpha=alpha, min_periods=length, adjust=False).mean() / (atr_s + 1e-12)
    
    # ADX
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di + 1e-12)
    adx = dx.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
    
    return plus_di, minus_di, adx

# ✅ v12.1 YENİ: ATR-based Dynamic SL/TP Hesaplama
def calculate_dynamic_sl_tp(df: pd.DataFrame, atr_sl_mult: float = 3.5, atr_tp_mult: float = 7.0) -> tuple:  # ✅ BACKTEST UYUMLU
    """
    ATR bazlı dinamik SL/TP hesapla
    
    Args:
        df: OHLCV DataFrame
        atr_sl_mult: ATR × bu değer = SL% (default: 3.5)
        atr_tp_mult: ATR × bu değer = TP% (default: 7.0)
    
    Returns:
        (sl_pct, tp_pct): Yüzde cinsinden SL ve TP değerleri
    """
    try:
        atr = _atr(df, 14)
        close = df["close"].astype(float)
        
        # ATR'ı yüzde olarak ifade et
        atr_pct = (atr.iloc[-1] / close.iloc[-1]) * 100
        
        # Dinamik SL/TP
        dynamic_sl = atr_pct * atr_sl_mult
        dynamic_tp = atr_pct * atr_tp_mult
        
        # Min/Max sınırları (%0.5-8 SL, %1-15 TP) - v32: MIN güncellendi
        dynamic_sl = max(0.5, min(dynamic_sl, 8.0))
        dynamic_tp = max(1.0, min(dynamic_tp, 15.0))
        
        return round(dynamic_sl, 2), round(dynamic_tp, 2)
    except Exception as e:
        _append_log_txt(f"⚠️ ATR SL/TP hesaplama hatası: {e}")
        return 3.0, 6.0  # Varsayılan değerler

# ============================================================================
# ✅ v12.1 YENİ: SMC (Smart Money Concepts) - Order Blocks, BOS, Liquidity Sweeps
# ============================================================================

def find_swing_points_smc(df: pd.DataFrame, left: int = 5, right: int = 5) -> Tuple[pd.Series, pd.Series]:
    """
    Swing High/Low noktalarını bul - NUMPY OPTİMİZE (~15x hız artışı)
    """
    # Numpy array'lere dönüştür (tek seferlik maliyet)
    highs = df["high"].to_numpy()
    lows = df["low"].to_numpy()
    n = len(df)
    
    # Sonuç dizileri (NaN ile dolu)
    swing_high_vals = np.full(n, np.nan)
    swing_low_vals = np.full(n, np.nan)
    
    # Döngü - numpy indexing ile
    for i in range(left, n - right):
        # Sol ve sağ pencereler
        left_highs = highs[i-left:i]
        right_highs = highs[i+1:i+right+1]
        left_lows = lows[i-left:i]
        right_lows = lows[i+1:i+right+1]
        
        # Swing High: Tüm komşulardan büyük veya eşit
        is_high = (highs[i] >= left_highs.max()) and (highs[i] >= right_highs.max())
        # Swing Low: Tüm komşulardan küçük veya eşit
        is_low = (lows[i] <= left_lows.min()) and (lows[i] <= right_lows.min())
        
        if is_high:
            swing_high_vals[i] = highs[i]
        if is_low:
            swing_low_vals[i] = lows[i]
    
    # Pandas Series olarak döndür (orijinal index'i koru)
    return pd.Series(swing_high_vals, index=df.index), pd.Series(swing_low_vals, index=df.index)

def find_order_blocks(df: pd.DataFrame, atr_mult: float = 1.0, max_age: int = 100) -> List[dict]:
    """
    Order Block'ları tespit et - NUMPY OPTİMİZE (~30x hız artışı)
    
    Bullish OB: Güçlü yükseliş öncesindeki son bearish mum (demand zone)
    Bearish OB: Güçlü düşüş öncesindeki son bullish mum (supply zone)
    """
    order_blocks = []
    
    # Numpy array'lere dönüştür
    opens = df["open"].to_numpy()
    closes = df["close"].to_numpy()
    highs = df["high"].to_numpy()
    lows = df["low"].to_numpy()
    
    # ATR hesapla
    atr = _atr(df, 14).to_numpy()
    n = len(df)
    
    # Vektörize ön hesaplamalar
    bodies = np.abs(closes - opens)
    is_green = closes > opens
    is_red = closes < opens
    
    for i in range(2, n - 1):
        atr_val = atr[i] if not np.isnan(atr[i]) else 1.0
        is_strong = bodies[i] > atr_val * atr_mult
        
        if not is_strong:
            continue
        
        # Bullish OB: Güçlü yeşil (i) + önceki kırmızı (i-1)
        if is_green[i] and is_red[i-1]:
            order_blocks.append({
                "index": i - 1,
                "type": "BULLISH",
                "high": float(highs[i-1]),
                "low": float(lows[i-1]),
                "strength": float(bodies[i] / max(atr_val, 1e-10)),
                "mitigated": False
            })
        
        # Bearish OB: Güçlü kırmızı (i) + önceki yeşil (i-1)
        elif is_red[i] and is_green[i-1]:
            order_blocks.append({
                "index": i - 1,
                "type": "BEARISH",
                "high": float(highs[i-1]),
                "low": float(lows[i-1]),
                "strength": float(bodies[i] / max(atr_val, 1e-10)),
                "mitigated": False
            })
    
    # Mitigation kontrolü (numpy slicing ile)
    for ob in order_blocks:
        start_idx = ob["index"] + 1
        end_idx = min(ob["index"] + max_age, n)
        
        if start_idx >= end_idx:
            continue
            
        if ob["type"] == "BULLISH":
            future_lows = lows[start_idx:end_idx]
            ob["mitigated"] = bool(np.any(future_lows <= ob["high"]))
        else:
            future_highs = highs[start_idx:end_idx]
            ob["mitigated"] = bool(np.any(future_highs >= ob["low"]))
    
    return order_blocks

def find_bos(df: pd.DataFrame, swing_left: int = 4, swing_right: int = 4) -> List[dict]:
    """
    Break of Structure (BOS) ve Change of Character (ChoCH) tespit et - NUMPY OPTİMİZE
    
    BOS: Trend devam ediyor (swing kırıldı)
    ChoCH: Trend değişti
    """
    bos_list = []
    swing_highs, swing_lows = find_swing_points_smc(df, swing_left, swing_right)
    
    # Numpy array'lere dönüştür
    closes = df["close"].to_numpy()
    sh_arr = swing_highs.to_numpy()
    sl_arr = swing_lows.to_numpy()
    
    last_sh_price = np.nan
    last_sl_price = np.nan
    current_trend = None  # "UP" veya "DOWN"
    
    n = len(df)
    start_idx = swing_left + swing_right
    
    for i in range(start_idx, n):
        # Swing noktalarını güncelle
        if not np.isnan(sh_arr[i]):
            last_sh_price = sh_arr[i]
        if not np.isnan(sl_arr[i]):
            last_sl_price = sl_arr[i]
        
        # Henüz swing bulunamadıysa devam
        if np.isnan(last_sh_price) or np.isnan(last_sl_price):
            continue
        
        close = closes[i]
        
        # Bullish BOS/ChoCH
        if close > last_sh_price:
            bos_type = "BULLISH_CHOCH" if current_trend == "DOWN" else "BULLISH_BOS"
            bos_list.append({
                "index": i,
                "type": bos_type,
                "price": float(close),
                "broken_price": float(last_sh_price)
            })
            current_trend = "UP"
            last_sh_price = close
        
        # Bearish BOS/ChoCH
        elif close < last_sl_price:
            bos_type = "BEARISH_CHOCH" if current_trend == "UP" else "BEARISH_BOS"
            bos_list.append({
                "index": i,
                "type": bos_type,
                "price": float(close),
                "broken_price": float(last_sl_price)
            })
            current_trend = "DOWN"
            last_sl_price = close
    
    return bos_list

def find_liquidity_sweeps(df: pd.DataFrame, swing_left: int = 4, swing_right: int = 4,
                          min_sweep_pct: float = 0.1, max_sweep_pct: float = 2.0,
                          reversal_bars: int = 3) -> List[dict]:
    """
    Liquidity Sweep tespit et (stop avcılığı) - NUMPY OPTİMİZE
    
    High Sweep: Swing high'ı geçip geri döndü
    Low Sweep: Swing low'u geçip geri döndü
    """
    sweeps = []
    swing_highs, swing_lows = find_swing_points_smc(df, swing_left, swing_right)
    
    # Numpy array'lere dönüştür
    highs = df["high"].to_numpy()
    lows = df["low"].to_numpy()
    closes = df["close"].to_numpy()
    sh_arr = swing_highs.to_numpy()
    sl_arr = swing_lows.to_numpy()
    
    n = len(df)
    active_highs, active_lows = {}, {}
    
    for i in range(n):
        # Yeni swing ekle
        if not np.isnan(sh_arr[i]):
            active_highs[i] = sh_arr[i]
        if not np.isnan(sl_arr[i]):
            active_lows[i] = sl_arr[i]
        
        # High sweep kontrolü
        for idx, swing_price in list(active_highs.items()):
            if idx >= i - swing_right:
                continue
            
            curr_high = highs[i]
            if swing_price <= 0:
                continue
                
            sweep_pct = ((curr_high - swing_price) / swing_price) * 100
            
            if min_sweep_pct <= sweep_pct <= max_sweep_pct:
                # Reversal kontrolü (numpy slicing)
                reversal = False
                if i + reversal_bars < n:
                    future_closes = closes[i+1:i+reversal_bars+1]
                    reversal = bool(np.all(future_closes < swing_price))
                
                sweeps.append({
                    "index": i,
                    "type": "HIGH_SWEEP",
                    "sweep_price": float(curr_high),
                    "swing_price": float(swing_price),
                    "reversal_confirmed": reversal
                })
                del active_highs[idx]
                break
        
        # Low sweep kontrolü
        for idx, swing_price in list(active_lows.items()):
            if idx >= i - swing_right:
                continue
            
            curr_low = lows[i]
            if swing_price <= 0:
                continue
                
            sweep_pct = ((swing_price - curr_low) / swing_price) * 100
            
            if min_sweep_pct <= sweep_pct <= max_sweep_pct:
                reversal = False
                if i + reversal_bars < n:
                    future_closes = closes[i+1:i+reversal_bars+1]
                    reversal = bool(np.all(future_closes > swing_price))
                
                sweeps.append({
                    "index": i,
                    "type": "LOW_SWEEP",
                    "sweep_price": float(curr_low),
                    "swing_price": float(swing_price),
                    "reversal_confirmed": reversal
                })
                del active_lows[idx]
                break
    
    return sweeps

def get_smc_signal(df: pd.DataFrame, lookback: int = 72, min_strength: int = 2, symbol: str = None) -> dict:
    """
    SMC birleşik sinyal üret (cached)
    
    Returns:
        {
            "signal": "BUY" | "SELL" | None,
            "strength": 0-3,
            "reasons": ["OB", "BOS", "SWEEP"],
            "ob_zone": "100.5-101.2" | None,
            "bos_type": "BULLISH_CHOCH" | None,
            "sweep_type": "LOW_SWEEP" | None
        }
    """
    try:
        # ✅ v51 HIZ OPT: Cache kontrolü
        if symbol:
            current_time = time.time()
            with _SMC_CACHE_LOCK:
                cached = _SMC_CACHE["data"].get(symbol)
                cached_time = _SMC_CACHE["time"].get(symbol, 0)
                if cached and (current_time - cached_time) < _SMC_CACHE_TTL:
                    return cached
        
        idx = len(df) - 1
        price = df["close"].iloc[-1]
        
        signal, strength, reasons = None, 0, []
        ob_zone, bos_type, sweep_type = None, None, None
        
        # Order Blocks hesapla
        obs = find_order_blocks(df, atr_mult=1.0, max_age=100)  # ✅ v51 FIX: 5m için 8 saat geçerlilik
        
        # OB kontrolü
        for ob in obs:
            if ob["mitigated"]:
                continue
            if idx - ob["index"] > lookback:
                continue
            
            if ob["type"] == "BULLISH" and ob["low"] <= price <= ob["high"]:
                strength += 1
                reasons.append("OB_BUY")
                ob_zone = f"{ob['low']:.4f}-{ob['high']:.4f}"
                signal = "BUY"
                break  # ✅ v51 FIX: OB için sadece 1 puan
            elif ob["type"] == "BEARISH" and ob["low"] <= price <= ob["high"]:
                strength += 1
                reasons.append("OB_SELL")
                ob_zone = f"{ob['low']:.4f}-{ob['high']:.4f}"
                signal = "SELL"
                break  # ✅ v51 FIX: OB için sadece 1 puan
        
        # BOS hesapla
        bos_list = find_bos(df, swing_left=4, swing_right=4)  # ✅ v51 FIX: 5m için 4/4 swing
        
        # ✅ v51 FIX: En taze BOS'u al (lookback penceresi içinde, reversed ile sondan başla)
        for bos in reversed(bos_list):
            if idx - bos["index"] <= lookback:  # ✅ v51 FIX: lookback penceresini kullan (72 bar = 6 saat)
                if "BULLISH" in bos["type"] and signal != "SELL":
                    strength += 1
                    reasons.append(bos["type"])
                    bos_type = bos["type"]
                    signal = signal or "BUY"
                    break  # En taze BOS bulundu
                elif "BEARISH" in bos["type"] and signal != "BUY":
                    strength += 1
                    reasons.append(bos["type"])
                    bos_type = bos["type"]
                    signal = signal or "SELL"
                    break  # En taze BOS bulundu
        
        # Sweeps hesapla
        sweeps = find_liquidity_sweeps(df, swing_left=4, swing_right=4)  # ✅ v51 FIX: 5m için 4/4 swing
        
        # ✅ v51 FIX: En taze Sweep'i al (lookback penceresi içinde, reversed ile sondan başla)
        for sw in reversed(sweeps):
            if idx - sw["index"] <= lookback and sw["reversal_confirmed"]:  # ✅ v51 FIX: lookback penceresini kullan
                if sw["type"] == "LOW_SWEEP" and signal != "SELL":
                    strength += 1
                    reasons.append("SWEEP_BUY")
                    sweep_type = "LOW_SWEEP"
                    signal = signal or "BUY"
                    break  # En taze Sweep bulundu
                elif sw["type"] == "HIGH_SWEEP" and signal != "BUY":
                    strength += 1
                    reasons.append("SWEEP_SELL")
                    sweep_type = "HIGH_SWEEP"
                    signal = signal or "SELL"
                    break  # En taze Sweep bulundu
        
        result = {
            "signal": signal if strength >= min_strength else None,
            "strength": strength,
            "reasons": reasons,
            "ob_zone": ob_zone,
            "bos_type": bos_type,
            "sweep_type": sweep_type
        }
        
        # ✅ v51 HIZ OPT: Cache'e kaydet
        if symbol:
            with _SMC_CACHE_LOCK:
                _SMC_CACHE["data"][symbol] = result
                _SMC_CACHE["time"][symbol] = time.time()
        
        return result
    except Exception as e:
        _append_log_txt(f"⚠️ SMC sinyal hatası: {e}")
        return {"signal": None, "strength": 0, "reasons": [], "ob_zone": None, "bos_type": None, "sweep_type": None}

# ============================================================================

# ============================================================================
# ✅ v12.1 YENİ: MARKET SENTIMENT (Funding Rate / Open Interest / Orderbook)
# ============================================================================

BINANCE_FUTURES_BASE = "https://fapi.binance.com"
BINANCE_SPOT_BASE = "https://api.binance.com"

def get_funding_rate(symbol: str) -> Optional[dict]:
    """
    Funding Rate çek (Futures)
    
    Negatif funding = Short baskısı → BULLISH (short squeeze potansiyeli)
    Pozitif funding = Long baskısı → BEARISH (long liquidation riski)
    """
    try:
        futures_symbol = symbol.replace("TRY", "USDT") if "TRY" in symbol else symbol
        
        url = f"{BINANCE_FUTURES_BASE}/fapi/v1/fundingRate"
        params = {"symbol": futures_symbol, "limit": 1}
        
        resp = http().get(url, params=params, timeout=5)
        
        if resp.status_code != 200:
            return None
        
        data = resp.json()
        if not data:
            return None
        
        latest = data[0]
        funding_rate = float(latest["fundingRate"])
        funding_pct = funding_rate * 100
        
        # Sinyal: Çok negatif = BULLISH, Çok pozitif = BEARISH
        if funding_pct < -0.05:
            signal = "BULLISH"
        elif funding_pct > 0.05:
            signal = "BEARISH"
        else:
            signal = "NEUTRAL"
        
        return {
            "symbol": futures_symbol,
            "funding_rate": funding_rate,
            "funding_rate_pct": funding_pct,
            "signal": signal
        }
    except Exception as e:
        return None


def get_open_interest_trend(symbol: str, period: str = "5m", limit: int = 30) -> Optional[dict]:
    """
    Open Interest değişim trendi (Futures)
    
    OI artıyor + Fiyat yukarı = BULLISH (yeni long'lar)
    OI artıyor + Fiyat aşağı = BEARISH (yeni short'lar)
    OI azalıyor = Trend zayıflıyor
    """
    try:
        futures_symbol = symbol.replace("TRY", "USDT") if "TRY" in symbol else symbol
        
        url = f"{BINANCE_FUTURES_BASE}/futures/data/openInterestHist"
        params = {"symbol": futures_symbol, "period": period, "limit": limit}
        
        resp = http().get(url, params=params, timeout=5)
        
        if resp.status_code != 200:
            return None
        
        data = resp.json()
        if len(data) < 2:
            return None
        
        first_oi = float(data[0]["sumOpenInterest"])
        last_oi = float(data[-1]["sumOpenInterest"])
        
        oi_change_pct = ((last_oi - first_oi) / first_oi) * 100 if first_oi > 0 else 0
        
        if oi_change_pct > 5:
            trend = "INCREASING"
        elif oi_change_pct < -5:
            trend = "DECREASING"
        else:
            trend = "STABLE"
        
        return {
            "symbol": futures_symbol,
            "current_oi": last_oi,
            "oi_change_pct": oi_change_pct,
            "trend": trend
        }
    except Exception as e:
        return None


def get_orderbook_imbalance(symbol: str, exchange: str = "Binance", depth: int = 50) -> Optional[dict]:
    """
    Orderbook derinlik analizi (Spot)
    
    Bid Volume > Ask Volume = BULLISH (alım baskısı)
    Ask Volume > Bid Volume = BEARISH (satış baskısı)
    """
    try:
        if exchange == "Binance TR":
            url = "https://api.binance.tr/api/v3/depth"
        else:
            url = f"{BINANCE_SPOT_BASE}/api/v3/depth"
        
        params = {"symbol": symbol, "limit": depth}
        
        resp = http().get(url, params=params, timeout=5)
        
        if resp.status_code != 200:
            return None
        
        data = resp.json()
        
        bid_volume = sum(float(bid[1]) for bid in data["bids"])
        ask_volume = sum(float(ask[1]) for ask in data["asks"])
        total_volume = bid_volume + ask_volume
        
        imbalance_pct = ((bid_volume - ask_volume) / total_volume) * 100 if total_volume > 0 else 0
        
        if imbalance_pct > 15:
            signal = "BULLISH"
        elif imbalance_pct < -15:
            signal = "BEARISH"
        else:
            signal = "NEUTRAL"
        
        # Spread
        best_bid = float(data["bids"][0][0]) if data["bids"] else 0
        best_ask = float(data["asks"][0][0]) if data["asks"] else 0
        spread_pct = ((best_ask - best_bid) / best_bid) * 100 if best_bid > 0 else 0
        
        return {
            "symbol": symbol,
            "bid_volume": bid_volume,
            "ask_volume": ask_volume,
            "imbalance_pct": imbalance_pct,
            "signal": signal,
            "spread_pct": spread_pct
        }
    except Exception as e:
        return None


def get_market_sentiment(symbol: str, exchange: str = "Binance") -> dict:
    """
    Birleşik Market Sentiment skoru (cached)
    
    Returns:
        {
            "funding": {...},
            "oi": {...},
            "orderbook": {...},
            "sentiment_score": -100 to +100,
            "signal": "STRONG_BUY" | "BUY" | "NEUTRAL" | "SELL" | "STRONG_SELL"
        }
    """
    # ✅ v51 HIZ OPT: Cache kontrolü
    current_time = time.time()
    with _SENTIMENT_CACHE_LOCK:
        cached = _SENTIMENT_CACHE["data"].get(symbol)
        cached_time = _SENTIMENT_CACHE["time"].get(symbol, 0)
        if cached and (current_time - cached_time) < _SENTIMENT_CACHE_TTL:
            return cached
    
    result = {
        "symbol": symbol,
        "funding": None,
        "oi": None,
        "orderbook": None,
        "sentiment_score": 0,
        "signal": "NEUTRAL",
        "reasons": []
    }
    
    score = 0
    reasons = []
    
    # 1. Funding Rate (±30 puan)
    funding = get_funding_rate(symbol)
    result["funding"] = funding
    
    if funding:
        if funding["signal"] == "BULLISH":
            score += 30
            reasons.append(f"Funding negatif ({funding['funding_rate_pct']:.3f}%)")
        elif funding["signal"] == "BEARISH":
            score -= 30
            reasons.append(f"Funding pozitif ({funding['funding_rate_pct']:.3f}%)")
    
    # 2. Open Interest (±20 puan)
    oi = get_open_interest_trend(symbol)
    result["oi"] = oi
    
    if oi:
        if oi["trend"] == "INCREASING":
            score += 20
            reasons.append(f"OI artıyor ({oi['oi_change_pct']:+.1f}%)")
        elif oi["trend"] == "DECREASING":
            score -= 20
            reasons.append(f"OI azalıyor ({oi['oi_change_pct']:+.1f}%)")
    
    # 3. Orderbook (±30 puan)
    orderbook = get_orderbook_imbalance(symbol, exchange)
    result["orderbook"] = orderbook
    
    if orderbook:
        if orderbook["signal"] == "BULLISH":
            score += 30
            reasons.append(f"Orderbook alım baskısı ({orderbook['imbalance_pct']:+.1f}%)")
        elif orderbook["signal"] == "BEARISH":
            score -= 30
            reasons.append(f"Orderbook satış baskısı ({orderbook['imbalance_pct']:+.1f}%)")
    
    # Final Sentiment
    result["sentiment_score"] = score
    result["reasons"] = reasons
    
    if score >= 50:
        result["signal"] = "STRONG_BUY"
    elif score >= 20:
        result["signal"] = "BUY"
    elif score <= -50:
        result["signal"] = "STRONG_SELL"
    elif score <= -20:
        result["signal"] = "SELL"
    else:
        result["signal"] = "NEUTRAL"
    
    # ✅ v51 HIZ OPT: Cache'e kaydet
    with _SENTIMENT_CACHE_LOCK:
        _SENTIMENT_CACHE["data"][symbol] = result
        _SENTIMENT_CACHE["time"][symbol] = time.time()
    
    return result

# ============================================================================
# ✅ v12.1 YENİ: SMART EXIT SİSTEMİ - Spot Piyasada Akıllı Çıkış
# ============================================================================

def detect_rsi_divergence(df: pd.DataFrame, lookback: int = 20, rsi_method: str = "sma") -> dict:
    """
    RSI Negatif Uyumsuzluk (Bearish Divergence) Tespiti
    
    Fiyat yeni tepe yaparken RSI düşüyorsa = SATIŞ SİNYALİ
    "Benzin bitti, araba yokuş aşağı kayacak"
    
    Args:
        rsi_method: RSI hesaplama yöntemi ("wilder", "ema", "sma")
    
    Returns:
        {"divergence": bool, "type": "BEARISH"/"BULLISH"/None, "strength": 0-100}
    """
    try:
        if len(df) < lookback + 10:
            return {"divergence": False, "type": None, "strength": 0}
        
        # RSI hesapla - ✅ v17: UI'dan seçilen yöntemi kullan
        close = df["close"]
        rsi = _rsi(close, 14, method=rsi_method)
        
        # Son lookback bar'da fiyat tepelerini bul (basit pivot)
        price_highs = []
        rsi_at_highs = []
        
        for i in range(len(df) - lookback, len(df) - 2):
            if i < 2:
                continue
            # Basit pivot high: önceki ve sonraki barlardan yüksek
            if df["high"].iloc[i] > df["high"].iloc[i-1] and df["high"].iloc[i] > df["high"].iloc[i+1]:
                if df["high"].iloc[i] > df["high"].iloc[i-2]:  # Daha güçlü filtre
                    price_highs.append((i, df["high"].iloc[i]))
                    rsi_at_highs.append(rsi.iloc[i])
        
        # En az 2 tepe gerekli
        if len(price_highs) < 2:
            return {"divergence": False, "type": None, "strength": 0}
        
        # Son 2 tepeyi karşılaştır
        last_price = price_highs[-1][1]
        prev_price = price_highs[-2][1]
        last_rsi = rsi_at_highs[-1]
        prev_rsi = rsi_at_highs[-2]
        
        # Bearish Divergence: Fiyat yükseliyor, RSI düşüyor
        if last_price > prev_price and last_rsi < prev_rsi:
            # Güç hesapla: RSI ne kadar düştü?
            rsi_drop = prev_rsi - last_rsi
            price_rise = ((last_price - prev_price) / prev_price) * 100
            strength = min(100, int(rsi_drop * 2 + price_rise * 10))
            
            return {
                "divergence": True,
                "type": "BEARISH",
                "strength": strength,
                "last_rsi": float(last_rsi),
                "prev_rsi": float(prev_rsi)
            }
        
        # Bullish Divergence: Fiyat düşüyor, RSI yükseliyor (Alım fırsatı)
        if last_price < prev_price and last_rsi > prev_rsi:
            rsi_rise = last_rsi - prev_rsi
            price_drop = ((prev_price - last_price) / prev_price) * 100
            strength = min(100, int(rsi_rise * 2 + price_drop * 10))
            
            return {
                "divergence": True,
                "type": "BULLISH",
                "strength": strength,
                "last_rsi": float(last_rsi),
                "prev_rsi": float(prev_rsi)
            }
        
        return {"divergence": False, "type": None, "strength": 0}
        
    except Exception as e:
        return {"divergence": False, "type": None, "strength": 0, "error": str(e)}


def detect_volume_climax(df: pd.DataFrame, volume_mult: float = 3.0) -> dict:
    """
    Hacim Yorgunluğu (Volume Climax) Tespiti
    
    Fiyat Bollinger Band dışına taşıyor + Hacim ortalamanın 3x üstünde
    = "Son alıcılar girdi, tepe yakın"
    
    Returns:
        {"climax": bool, "type": "BUYING"/"SELLING"/None, "volume_ratio": float}
    """
    try:
        if len(df) < 30:
            return {"climax": False, "type": None, "volume_ratio": 0}
        
        close = df["close"]
        high = df["high"]
        volume = df["volume"]
        
        # Bollinger Bands
        sma20 = close.rolling(20).mean()
        std20 = close.rolling(20).std()
        bb_upper = sma20 + 2 * std20
        bb_lower = sma20 - 2 * std20
        
        # Volume SMA
        vol_sma = volume.rolling(20).mean()
        
        last_close = close.iloc[-1]
        last_high = high.iloc[-1]
        last_low = df["low"].iloc[-1]
        last_vol = volume.iloc[-1]
        last_bb_upper = bb_upper.iloc[-1]
        last_bb_lower = bb_lower.iloc[-1]
        last_vol_sma = vol_sma.iloc[-1]
        
        if last_vol_sma == 0:
            return {"climax": False, "type": None, "volume_ratio": 0}
        
        volume_ratio = last_vol / last_vol_sma
        
        # Buying Climax: Fiyat BB üstüne taştı + Volume spike
        if last_high > last_bb_upper * 1.01 and volume_ratio >= volume_mult:
            return {
                "climax": True,
                "type": "BUYING_CLIMAX",  # Satış sinyali (tepe)
                "volume_ratio": float(volume_ratio),
                "bb_breach_pct": float((last_high - last_bb_upper) / last_bb_upper * 100)
            }
        
        # Selling Climax: Fiyat BB altına düştü + Volume spike
        if last_low < last_bb_lower * 0.99 and volume_ratio >= volume_mult:
            return {
                "climax": True,
                "type": "SELLING_CLIMAX",  # Alım sinyali (dip)
                "volume_ratio": float(volume_ratio),
                "bb_breach_pct": float((last_bb_lower - last_low) / last_bb_lower * 100)
            }
        
        return {"climax": False, "type": None, "volume_ratio": float(volume_ratio)}
        
    except Exception as e:
        return {"climax": False, "type": None, "volume_ratio": 0, "error": str(e)}


def find_supply_zones(df: pd.DataFrame, max_age: int = 100) -> list:
    """
    Supply Zone (Direnç Bölgesi) Tespiti
    
    Bearish Order Block'ları hedef olarak kullanır.
    Fiyat bu bölgelere geldiğinde satış yapılmalı.
    
    Returns:
        [{zone_high, zone_low, age, strength}]
    """
    try:
        # Mevcut find_order_blocks fonksiyonunu kullan
        obs = find_order_blocks(df, atr_mult=1.0, max_age=max_age)
        
        # Sadece BEARISH (Supply) zone'ları filtrele
        supply_zones = []
        current_idx = len(df) - 1
        current_price = df["close"].iloc[-1]
        
        for ob in obs:
            if ob["type"] == "BEARISH" and not ob.get("mitigated", False):
                age = current_idx - ob["index"]
                if age <= max_age:
                    # Fiyatın üstündeki zone'ları al (hedef olarak)
                    if ob["low"] > current_price:
                        supply_zones.append({
                            "zone_high": ob["high"],
                            "zone_low": ob["low"],
                            "age": age,
                            "index": ob["index"]
                        })
        
        # En yakın zone'u öne al
        supply_zones.sort(key=lambda x: x["zone_low"])
        
        return supply_zones
        
    except Exception as e:
        return []


def check_smart_exit(df: pd.DataFrame, position: dict, settings: dict = None) -> dict:
    """
    Spot Pozisyonlar için Akıllı Çıkış Kontrolü
    
    Birden fazla çıkış sinyalini kontrol eder ve en güçlü olanı döner.
    
    Args:
        df: OHLCV DataFrame
        position: Mevcut pozisyon bilgisi
        settings: Çıkış ayarları (thresholds)
    
    Returns:
        {
            "should_exit": bool,
            "exit_type": str,  # "RSI_EXTREME", "BB_BLAST", "VOLUME_CLIMAX", "SUPPLY_ZONE", "RSI_DIVERGENCE"
            "urgency": "HIGH"/"MEDIUM"/"LOW",
            "reasons": [str],
            "partial_exit_pct": float  # 0 = tam çıkış, 50 = yarı çıkış
        }
    """
    try:
        if len(df) < 50:
            return {"should_exit": False, "exit_type": None, "urgency": None, "reasons": []}
        
        settings = settings or {}
        
        # ✅ v16 FIX: UI'dan seçilen RSI metodunu kullan
        rsi_method = settings.get("rsi_method", "sma")
        
        # ✅ v12.1 GÜNCELLEME: Kademeli RSI Seviyeleri
        # Spot piyasada kripto volatilitesi yüksek, tek eşik yetersiz
        rsi_climax_threshold = settings.get("rsi_climax", 85)      # HARD EXIT - Soru sorma, sat
        rsi_danger_threshold = settings.get("rsi_danger", 80)      # Stop daralt, divergence ara
        rsi_warning_threshold = settings.get("rsi_warning", 70)    # TP1 bölgesi, dikkatli ol
        
        # ✅ v17 FIX: bb_breach_pct → bb_exit_pct (UI key ile uyumlu)
        bb_breach_pct = settings.get("bb_exit_pct", 2.0)
        volume_climax_mult = settings.get("volume_climax_mult", 3.0)
        
        result = {
            "should_exit": False,
            "exit_type": None,
            "urgency": None,
            "reasons": [],
            "partial_exit_pct": 0,
            "action": None,  # "HARD_EXIT", "TIGHTEN_STOP", "PARTIAL_TP1", "WARNING"
            "details": {}
        }
        
        close = df["close"]
        high = df["high"]
        
        # RSI hesapla - v16: UI'dan seçilen metod kullanılıyor
        rsi = _rsi(close, 14, method=rsi_method)
        last_rsi = rsi.iloc[-1]
        prev_rsi = rsi.iloc[-2] if len(rsi) > 1 else last_rsi
        
        # Bollinger Bands
        sma20 = close.rolling(20).mean()
        std20 = close.rolling(20).std()
        bb_upper = sma20.iloc[-1] + 2 * std20.iloc[-1]
        
        last_close = close.iloc[-1]
        last_high = high.iloc[-1]
        
        # ═══════════════════════════════════════════════════════════════════════
        # 🔴 SEVİYE 1: RSI CLIMAX (85+) - HARD EXIT
        # 15dk/1s grafikte RSI 85+ = Buying Climax, %90 dönüş gelir
        # ═══════════════════════════════════════════════════════════════════════
        if last_rsi > rsi_climax_threshold:
            result["should_exit"] = True
            result["exit_type"] = "RSI_CLIMAX"
            result["urgency"] = "CRITICAL"
            result["action"] = "HARD_EXIT"
            result["partial_exit_pct"] = 0  # TAM ÇIKIŞ
            result["reasons"].append(f"🔴 RSI CLIMAX: {last_rsi:.1f} > {rsi_climax_threshold} (Tepe noktası!)")
            result["details"]["rsi"] = float(last_rsi)
            result["details"]["rsi_level"] = "CLIMAX"
            return result  # EN YÜKSEK ÖNCELİK - SORU SORMA SAT
        
        # ═══════════════════════════════════════════════════════════════════════
        # 🟠 SEVİYE 2: RSI DANGER (80-85) + DIVERGENCE = ACİL ÇIKIŞ
        # RSI şişmiş ve momentum düşüyor = Tepe yakın
        # ═══════════════════════════════════════════════════════════════════════
        if last_rsi > rsi_danger_threshold:
            # Basit ve güçlü Bearish Divergence kontrolü
            # Son 5 barın en yüksek fiyatı şu anki fiyat, ama RSI düşüyor
            lookback = 5
            recent_price_high = high.iloc[-lookback:].max()
            recent_rsi_high = rsi.iloc[-lookback:].max()
            
            is_price_at_high = last_close >= (recent_price_high * 0.998)  # Fiyat tepede
            is_rsi_weak = last_rsi < (recent_rsi_high - 2.0)  # RSI en az 2 puan düşük
            
            if is_price_at_high and is_rsi_weak:
                # DIVERGENCE + DANGER ZONE = ACİL ÇIKIŞ
                result["should_exit"] = True
                result["exit_type"] = "RSI_DIVERGENCE_DANGER"
                result["urgency"] = "HIGH"
                result["action"] = "HARD_EXIT"
                result["partial_exit_pct"] = 0  # TAM ÇIKIŞ
                result["reasons"].append(f"🟠 RSI DANGER + DIVERGENCE: RSI {last_rsi:.1f} (tepe: {recent_rsi_high:.1f})")
                result["reasons"].append(f"   Fiyat tepede ama momentum düşüyor!")
                result["details"]["rsi"] = float(last_rsi)
                result["details"]["rsi_high"] = float(recent_rsi_high)
                result["details"]["rsi_level"] = "DANGER_DIVERGENCE"
                return result
            else:
                # Divergence yok ama RSI yüksek = Stop Daralt
                result["action"] = "TIGHTEN_STOP"
                result["reasons"].append(f"⚠️ RSI DANGER: {last_rsi:.1f} - Stop'u daralt!")
                result["details"]["rsi"] = float(last_rsi)
                result["details"]["rsi_level"] = "DANGER"
                result["details"]["recommended_sl_pct"] = 0.5  # %0.5 stop önerisi
        
        # ═══════════════════════════════════════════════════════════════════════
        # 🟡 SEVİYE 3: RSI WARNING (70-80) + DIVERGENCE = PARTIAL TP
        # Fiyat güçlendi ama henüz tehlike yok, kısmi kar al
        # ═══════════════════════════════════════════════════════════════════════
        if rsi_warning_threshold < last_rsi <= rsi_danger_threshold:
            # Basit Bearish Divergence kontrolü
            lookback = 5
            recent_price_high = high.iloc[-lookback:].max()
            recent_rsi_high = rsi.iloc[-lookback:].max()
            
            is_price_at_high = last_close >= (recent_price_high * 0.998)
            is_rsi_weak = last_rsi < (recent_rsi_high - 2.0)
            
            if is_price_at_high and is_rsi_weak:
                # WARNING + DIVERGENCE = Kısmi TP
                result["should_exit"] = True
                result["exit_type"] = "RSI_DIVERGENCE_WARNING"
                result["urgency"] = "MEDIUM"
                result["action"] = "PARTIAL_TP1"
                result["partial_exit_pct"] = 50  # %50 sat (TP1)
                result["reasons"].append(f"🟡 RSI WARNING + DIVERGENCE: RSI {last_rsi:.1f}")
                result["reasons"].append(f"   Kısmi kâr al (%50), kalanı trailing ile takip et")
                result["details"]["rsi"] = float(last_rsi)
                result["details"]["rsi_level"] = "WARNING_DIVERGENCE"
            else:
                # Sadece uyarı
                result["action"] = "WARNING"
                result["reasons"].append(f"ℹ️ RSI WARNING: {last_rsi:.1f} - Dikkatli ol, tepeler yakın olabilir")
                result["details"]["rsi"] = float(last_rsi)
                result["details"]["rsi_level"] = "WARNING"
        
        # ═══════════════════════════════════════════════════════════════════════
        # 🔴 BOLLINGER BAND TAŞMA - ACİL ÇIKIŞ
        # BB dışına taşma + RSI yüksek = Çok tehlikeli
        # ═══════════════════════════════════════════════════════════════════════
        bb_breach = ((last_high - bb_upper) / bb_upper) * 100
        if bb_breach > bb_breach_pct:
            # BB taşması varsa ve RSI de yüksekse daha tehlikeli
            if last_rsi > rsi_warning_threshold:
                result["should_exit"] = True
                result["exit_type"] = "BB_BLAST"
                result["urgency"] = "HIGH"
                result["action"] = "HARD_EXIT"
                result["partial_exit_pct"] = 0
                result["reasons"].append(f"🔴 BB BLAST: Fiyat BB'nin %{bb_breach:.1f} üstünde + RSI {last_rsi:.1f}")
                result["details"]["bb_breach_pct"] = float(bb_breach)
                return result
            else:
                # RSI düşük ama BB taşmış = Dikkat
                result["reasons"].append(f"⚠️ BB Taşma: %{bb_breach:.1f} (RSI düşük, izle)")
                result["details"]["bb_breach_pct"] = float(bb_breach)
        
        # ═══════════════════════════════════════════════════════════════════════
        # 🟡 VOLUME CLIMAX - v16: Otomatik satış seçeneği eklendi
        # Son alıcılar girmiş olabilir
        # ═══════════════════════════════════════════════════════════════════════
        volume_climax_auto = settings.get("volume_climax_auto", False)  # v16: UI'dan otomatik satış ayarı
        vol_climax = detect_volume_climax(df, volume_climax_mult)
        if vol_climax["climax"] and vol_climax["type"] == "BUYING_CLIMAX":
            if not result["should_exit"]:
                result["should_exit"] = True
                result["exit_type"] = "VOLUME_CLIMAX"
                # v16: Otomatik satış açıksa HIGH + HARD_EXIT, kapalıysa MEDIUM + uyarı
                if volume_climax_auto:
                    result["urgency"] = "HIGH"
                    result["action"] = "HARD_EXIT"
                    result["partial_exit_pct"] = 0  # Tam çıkış
                else:
                    result["urgency"] = "MEDIUM"
                    result["action"] = "TELEGRAM_ALERT"  # v16: Sadece Telegram uyarısı
                    result["partial_exit_pct"] = 0
            result["reasons"].append(f"📊 Volume Climax: {vol_climax['volume_ratio']:.1f}x ortalama")
            result["details"]["volume_ratio"] = vol_climax["volume_ratio"]
            result["details"]["volume_climax_auto"] = volume_climax_auto  # v16: Flag
        
        # ═══════════════════════════════════════════════════════════════════════
        # 🟢 SUPPLY ZONE YAKLAŞIMI - DÜŞÜK ÖNCELİK
        # ═══════════════════════════════════════════════════════════════════════
        supply_zones = find_supply_zones(df, max_age=100)  # ✅ v51 FIX: 5m için 8 saat geçerlilik
        if supply_zones:
            nearest_zone = supply_zones[0]
            distance_to_zone = ((nearest_zone["zone_low"] - last_close) / last_close) * 100
            
            if distance_to_zone <= 1.0:
                if not result["should_exit"]:
                    result["should_exit"] = True
                    result["exit_type"] = "SUPPLY_ZONE"
                    result["urgency"] = "LOW"
                    result["action"] = "PARTIAL_TP1"
                    result["partial_exit_pct"] = 30
                result["reasons"].append(f"🟢 Supply Zone yakın: %{distance_to_zone:.1f}")
                result["details"]["supply_zone"] = nearest_zone
        
        # ═══════════════════════════════════════════════════════════════════════
        # 📊 DETAYLI RSI DIVERGENCE (Eski mantık - yedek)
        # ═══════════════════════════════════════════════════════════════════════
        if not result["should_exit"] and last_rsi > 65:
            # ✅ v17: UI'dan seçilen RSI yöntemini kullan
            divergence = detect_rsi_divergence(df, lookback=20, rsi_method=rsi_method)
            if divergence["divergence"] and divergence["type"] == "BEARISH":
                if divergence["strength"] >= 40:
                    result["should_exit"] = True
                    result["exit_type"] = "RSI_DIVERGENCE"
                    result["urgency"] = "MEDIUM"
                    result["action"] = "PARTIAL_TP1"
                    result["partial_exit_pct"] = 50
                    result["reasons"].append(f"📊 RSI Divergence (detaylı): güç={divergence['strength']}")
                    result["details"]["divergence"] = divergence
        # ═══════════════════════════════════════════════════════════════════════
        # 6. RSI UYARI BÖLGESİ (Çıkış yok, sadece not)
        # ✅ v52 FIX: rsi_extreme_threshold → rsi_danger_threshold (tanımsız değişken düzeltildi)
        # ═══════════════════════════════════════════════════════════════════════
        if last_rsi > rsi_warning_threshold and last_rsi <= rsi_danger_threshold:
            # Momentum düşüyorsa uyar
            if prev_rsi > last_rsi:
                result["reasons"].append(f"⚠️ RSI uyarı: {last_rsi:.1f} (momentum düşüyor)")
                result["details"]["rsi_warning"] = True
        
        return result
        
    except Exception as e:
        return {
            "should_exit": False,
            "exit_type": None,
            "urgency": None,
            "reasons": [f"Hata: {str(e)}"],
            "error": str(e)
        }

# ============================================================================
def calculate_volatility_position_size(
    balance: float, 
    base_risk_pct: float, 
    sl_pct: float, 
    df: pd.DataFrame = None,
    min_size_pct: float = 10.0,
    max_size_pct: float = 80.0
) -> float:
    """
    Volatilite bazlı pozisyon boyutu hesapla
    
    Mantık: Sabit risk, değişken pozisyon
    - Yüksek volatilite → Küçük pozisyon
    - Düşük volatilite → Büyük pozisyon
    
    Args:
        balance: Toplam bakiye
        base_risk_pct: İşlem başı risk yüzdesi (örn: 2.0)
        sl_pct: Stop-loss yüzdesi
        df: OHLCV DataFrame (volatilite hesabı için)
        min_size_pct: Minimum pozisyon boyutu (bakiye %)
        max_size_pct: Maksimum pozisyon boyutu (bakiye %)
    
    Returns:
        position_size: Pozisyon büyüklüğü ($)
    """
    try:
        # Temel hesap: Position = Risk$ / SL%
        risk_amount = balance * (base_risk_pct / 100)
        base_position = risk_amount / (sl_pct / 100)
        
        # Volatilite ayarlaması
        vol_adj = 1.0
        if df is not None and len(df) >= 50:
            atr = _atr(df, 14)
            close = df["close"].astype(float)
            atr_pct = (atr / close) * 100
            
            # Mevcut vs ortalama volatilite
            current_vol = atr_pct.iloc[-1]
            avg_vol = atr_pct.rolling(50).mean().iloc[-1]
            
            if avg_vol > 0:
                vol_ratio = current_vol / avg_vol
                # Yüksek vol = düşük pozisyon (ters orantı)
                vol_adj = 1.0 / max(vol_ratio, 0.5)
                vol_adj = max(0.3, min(vol_adj, 1.5))  # %30-150 arası
        
        # Ayarlanmış pozisyon
        adjusted_position = base_position * vol_adj
        
        # Min/Max sınırları
        min_size = balance * (min_size_pct / 100)
        max_size = balance * (max_size_pct / 100)
        adjusted_position = max(min_size, min(adjusted_position, max_size))
        
        return round(adjusted_position, 2)
    except Exception as e:
        _append_log_txt(f"⚠️ Position sizing hatası: {e}")
        # Fallback: bakiyenin %50'si
        return balance * 0.5


# ═══════════════════════════════════════════════════════════════════════
# ✅ v17: Smart Position Sizing (Score + Regime + Drawdown)
# ═══════════════════════════════════════════════════════════════════════

def calculate_smart_position_size(
    balance: float,
    sl_pct: float,
    score: int = 50,
    regime: str = "BULL",
    consecutive_losses: int = 0,
    df: pd.DataFrame = None,
    base_risk_pct: float = 2.0,
    min_size_pct: float = 10.0,
    max_size_pct: float = 80.0,
    # Score multipliers
    score_high_threshold: int = 70,
    score_high_mult: float = 1.5,
    score_mid_threshold: int = 60,
    score_mid_mult: float = 1.0,
    score_low_mult: float = 0.7,
    # Regime multipliers
    regime_bull_mult: float = 1.0,
    regime_range_mult: float = 0.6,
    regime_bear_mult: float = 0.4,
    # Drawdown protection
    consecutive_loss_threshold: int = 3,
    consecutive_loss_mult: float = 0.5
) -> dict:
    """
    ✅ v17: Akıllı pozisyon boyutu hesapla (Score + Regime + DD + Volatility)
    
    Mantık:
    - Yüksek skor → Büyük pozisyon (1.5x)
    - RANGE/BEAR rejim → Küçük pozisyon
    - Üst üste kayıp → Koruma modu (0.5x)
    - Yüksek volatilite → Küçük pozisyon
    
    Returns:
        {
            "position_size": float,
            "final_multiplier": float,
            "reasoning": str,
            "multipliers": {...}
        }
    """
    try:
        # 1. Base pozisyon
        risk_amount = balance * (base_risk_pct / 100)
        base_position = risk_amount / (sl_pct / 100) if sl_pct > 0 else balance * 0.5
        
        # 2. Score multiplier
        if score >= score_high_threshold:
            score_mult = score_high_mult
            score_reason = f"HIGH({score}≥{score_high_threshold})"
        elif score >= score_mid_threshold:
            score_mult = score_mid_mult
            score_reason = f"MID({score_mid_threshold}≤{score}<{score_high_threshold})"
        else:
            score_mult = score_low_mult
            score_reason = f"LOW({score}<{score_mid_threshold})"
        
        # 3. Regime multiplier
        regime_upper = regime.upper() if regime else "UNKNOWN"
        if regime_upper == "BULL":
            regime_mult = regime_bull_mult
            regime_reason = "BULL"
        elif regime_upper == "RANGE":
            regime_mult = regime_range_mult
            regime_reason = "RANGE"
        elif regime_upper == "BEAR":
            regime_mult = regime_bear_mult
            regime_reason = "BEAR"
        else:
            regime_mult = 1.0
            regime_reason = "UNKNOWN"
        
        # 4. Drawdown protection
        if consecutive_losses >= consecutive_loss_threshold:
            dd_mult = consecutive_loss_mult
            dd_reason = f"PROT({consecutive_losses}≥{consecutive_loss_threshold})"
        else:
            dd_mult = 1.0
            dd_reason = "OK"
        
        # 5. Volatility adjustment
        vol_mult = 1.0
        vol_reason = "N/A"
        if df is not None and len(df) >= 50:
            try:
                atr = _atr(df, 14)
                close = df["close"].astype(float)
                atr_pct = (atr / close) * 100
                current_vol = float(atr_pct.iloc[-1])
                avg_vol = float(atr_pct.rolling(50).mean().iloc[-1])
                
                if avg_vol > 0:
                    vol_ratio = current_vol / avg_vol
                    vol_mult = 1.0 / max(vol_ratio, 0.5)
                    vol_mult = max(0.5, min(vol_mult, 1.3))
                    vol_reason = f"VOL({vol_ratio:.1f}x)"
            except:
                pass
        
        # 6. Final multiplier
        final_mult = score_mult * regime_mult * dd_mult * vol_mult
        
        # 7. Adjusted position
        adjusted_position = base_position * final_mult
        
        # 8. Min/Max sınırları
        min_size = balance * (min_size_pct / 100)
        max_size = balance * (max_size_pct / 100)
        final_position = max(min_size, min(adjusted_position, max_size))
        
        # 9. Reasoning
        parts = []
        if score_mult != 1.0:
            parts.append(f"Score:{score_mult:.1f}x")
        if regime_mult != 1.0:
            parts.append(f"Rgm:{regime_mult:.1f}x")
        if dd_mult != 1.0:
            parts.append(f"DD:{dd_mult:.1f}x")
        if vol_mult != 1.0:
            parts.append(f"Vol:{vol_mult:.1f}x")
        reasoning = " × ".join(parts) if parts else "Standard"
        
        return {
            "position_size": round(final_position, 2),
            "final_multiplier": round(final_mult, 3),
            "reasoning": reasoning,
            "base_position": round(base_position, 2),
            "multipliers": {
                "score": (score_mult, score_reason),
                "regime": (regime_mult, regime_reason),
                "drawdown": (dd_mult, dd_reason),
                "volatility": (vol_mult, vol_reason)
            }
        }
    except Exception as e:
        _append_log_txt(f"⚠️ Smart Position Sizing hatası: {e}")
        return {
            "position_size": balance * 0.5,
            "final_multiplier": 1.0,
            "reasoning": "ERROR",
            "base_position": balance * 0.5,
            "multipliers": {}
        }


def get_consecutive_losses(symbol: str = None) -> int:
    """
    Son üst üste kayıp sayısını hesapla
    ✅ v17: 15 saniyelik cache eklendi
    """
    # ✅ v17: Cache kontrolü
    cache_key = f"consec_loss_{symbol or 'global'}"
    cached = _GLOBAL_DATA_STORE.get("_consec_loss_cache", {})
    if cache_key in cached:
        cache_time, cache_data = cached[cache_key]
        if time.time() - cache_time < 15:  # 15 saniye cache
            return cache_data
    
    try:
        with get_db_conn() as conn:
            query = "SELECT pnl_pct FROM trade_analytics WHERE status = 'CLOSED'"
            if symbol:
                query += f" AND symbol = '{symbol}'"
            query += " ORDER BY exit_time DESC LIMIT 20"
            
            df = pd.read_sql(query, conn)
            
            if len(df) == 0:
                return 0
            
            consec_loss = 0
            for pnl in df['pnl_pct']:
                if pnl <= 0:
                    consec_loss += 1
                else:
                    break
            
            # ✅ v17: Cache'e kaydet
            if "_consec_loss_cache" not in _GLOBAL_DATA_STORE:
                _GLOBAL_DATA_STORE["_consec_loss_cache"] = {}
            _GLOBAL_DATA_STORE["_consec_loss_cache"][cache_key] = (time.time(), consec_loss)
            
            return consec_loss
    except:
        return 0


def make_features(df: pd.DataFrame, rsi_method: str = "sma") -> pd.DataFrame:
    """
    ✅ v4: Geliştirilmiş AI feature'ları
    
    Args:
        rsi_method: RSI hesaplama yöntemi ("wilder", "ema", "sma") - ✅ v17
    
    Orijinal feature'lar + YENİ:
    - price_pos_20/50: Fiyat pozisyonu (zirve/dip tespiti)
    - trend_dir: Trend yönü ve gücü
    - ema_cross: EMA8/21 cross
    - macd_diff: MACD histogram
    - roc_10/20: Rate of Change
    - bb_width/pos: Bollinger Band
    - vol_regime: Volatilite rejimi
    - trend_regime: Trend rejimi
    """
    X = pd.DataFrame(index=df.index)
    close = df["close"].astype(float)
    high = df["high"].astype(float)
    low = df["low"].astype(float)
    vol = df["volume"].astype(float)
    
    # === ORİJİNAL FEATURE'LAR ===
    X["r1"] = np.log(close/close.shift(1)).fillna(0.0)
    X["r3"] = np.log(close/close.shift(3)).fillna(0.0)
    X["r5"] = np.log(close/close.shift(5)).fillna(0.0)
    X["vchg1"] = vol.pct_change(1).replace([np.inf,-np.inf],0).fillna(0.0)
    X["vchg5"] = vol.pct_change(5).replace([np.inf,-np.inf],0).fillna(0.0)
    
    ema21 = ema(close, 21)
    ema55 = ema(close, 55)
    X["ema_gap_21"] = (close - ema21) / (ema21 + 1e-12)
    X["ema_gap_55"] = (close - ema55) / (ema55 + 1e-12)
    
    # ✅ v17: UI'dan seçilen RSI yöntemini kullan
    X["rsi14"] = _rsi(close, 14, method=rsi_method).fillna(50.0)
    atr14 = _atr(df, 14)
    X["atr14"] = atr14 / (close + 1e-12)
    
    # ✅ v88: ADX hesaplaması _dmi_adx ile (ta bağımlılığı kaldırıldı)
    try:
        adx_pos, adx_neg, adx_14 = _dmi_adx(df, 14)
        X["adx_14"] = adx_14.fillna(25.0)
        X["adx_pos"] = adx_pos.fillna(20.0)
        X["adx_neg"] = adx_neg.fillna(20.0)
    except:
        X["adx_14"] = 25.0
        X["adx_pos"] = 20.0
        X["adx_neg"] = 20.0
    
    # Stochastic (ta kütüphanesi ile)
    if ta:
        stoch = ta.momentum.StochasticOscillator(high, low, close, window=14, smooth_window=3)
        X["stoch_k"] = stoch.stoch().fillna(50.0)
        X["stoch_d"] = stoch.stoch_signal().fillna(50.0)
    else:
        X["stoch_k"] = 50.0
        X["stoch_d"] = 50.0
    
    # === YENİ v4 FEATURE'LAR ===
    
    # Price Position (ZİRVE/DİP TESPİTİ) - AI'ın zirvelerde almasını engelleyecek!
    high_20 = high.rolling(20).max()
    low_20 = low.rolling(20).min()
    X["price_pos_20"] = (close - low_20) / (high_20 - low_20 + 1e-12)
    
    high_50 = high.rolling(50).max()
    low_50 = low.rolling(50).min()
    X["price_pos_50"] = (close - low_50) / (high_50 - low_50 + 1e-12)
    
    # EMA Cross (trend yönü)
    ema8 = ema(close, 8)
    X["ema_cross"] = (ema8 - ema21) / (ema21 + 1e-12) * 100
    
    # Trend yönü (ADX ile)
    X["trend_dir"] = np.where(X["adx_pos"] > X["adx_neg"], 1, -1) * X["adx_14"] / 100
    
    # MACD histogram
    ema12 = ema(close, 12)
    ema26 = ema(close, 26)
    macd = ema12 - ema26
    signal = ema(macd, 9)
    X["macd_diff"] = (macd - signal) / (close + 1e-12) * 100
    
    # ROC (Rate of Change)
    X["roc_10"] = (close - close.shift(10)) / (close.shift(10) + 1e-12) * 100
    X["roc_20"] = (close - close.shift(20)) / (close.shift(20) + 1e-12) * 100
    
    # Bollinger Bands
    sma20 = close.rolling(20).mean()
    std20 = close.rolling(20).std()
    bb_upper = sma20 + 2 * std20
    bb_lower = sma20 - 2 * std20
    X["bb_width"] = (bb_upper - bb_lower) / (sma20 + 1e-12)
    X["bb_pos"] = (close - bb_lower) / (bb_upper - bb_lower + 1e-12)
    
    # Volatilite rejimi
    atr_ma = atr14.rolling(50).mean()
    X["vol_regime"] = atr14 / (atr_ma + 1e-12)
    
    # Trend rejimi
    ema50 = ema(close, 50)
    X["trend_regime"] = (ema50 - ema50.shift(10)) / (ema50.shift(10) + 1e-12) * 100
    
    # Volume trend
    vol_ma20 = vol.rolling(20).mean()
    X["vol_ratio"] = vol / (vol_ma20 + 1e-12)
    
    return X.fillna(0).astype(np.float32)

# ✅ v4: Bar aralığına göre optimize edilmiş threshold'lar (Backtest sonuçlarından)
INTERVAL_THRESHOLDS = {
    "1m":  {"buy_thr": 0.92, "sell_thr": 0.42, "train_bars": 10000},
    "5m":  {"buy_thr": 0.75, "sell_thr": 0.40, "train_bars": 8300},  # v52 GOLD: 0.90→0.75, 0.45→0.40
    "15m": {"buy_thr": 0.89, "sell_thr": 0.46, "train_bars": 7200},
    "1h":  {"buy_thr": 0.84, "sell_thr": 0.51, "train_bars": 3800},
    "4h":  {"buy_thr": 0.80, "sell_thr": 0.55, "train_bars": 2000},
}

# ✅ v4: Rejime göre threshold ayarlaması
REGIME_ADJUSTMENTS = {
    "bull":  {"buy_adj": -0.03, "sell_adj": +0.03},  # Agresif (daha fazla sinyal)
    "range": {"buy_adj": 0.00,  "sell_adj": 0.00},   # Nötr
    "bear":  {"buy_adj": +0.03, "sell_adj": -0.03},  # Muhafazakar (daha az sinyal)
}

def detect_market_regime(df: pd.DataFrame, return_adx: bool = False, adx_threshold: float = None):
    """
    ✅ v52: EMA8/21 + DI doğrulama (Hibrit) - 5m bar için optimize
    ✅ v12: ADX eşiği UI'dan ayarlanabilir (default 25)
    ✅ v12: return_adx=True ile ADX değerini de döndürür
    
    Karar mantığı:
    - ADX > threshold AND EMA8 > EMA21 AND DI+ > DI- → BULL
    - ADX > threshold AND EMA8 < EMA21 AND DI- > DI+ → BEAR
    - ADX <= threshold veya EMA/DI çelişki → RANGE
    
    Returns:
        return_adx=False: "bull" | "bear" | "range"
        return_adx=True: ("bull" | "bear" | "range", adx_value)
    """
    close = df["close"].astype(float)
    high = df["high"].astype(float)
    low = df["low"].astype(float)
    
    # ✅ v52: Kısa EMA'lar (5m scalping için optimize)
    ema8 = ema(close, 8)    # ~40 dk geriye bakış (5m bar)
    ema21 = ema(close, 21)  # ~105 dk geriye bakış (5m bar)
    ema_bullish = ema8.iloc[-1] > ema21.iloc[-1]
    
    # ✅ v88: ADX ve DI hesaplaması _dmi_adx ile (ta bağımlılığı kaldırıldı)
    di_bullish = True  # Varsayılan
    try:
        di_plus, di_minus, adx_series = _dmi_adx(df, 14)
        adx = adx_series.iloc[-1]
        di_bullish = di_plus.iloc[-1] > di_minus.iloc[-1]
        
        # NaN kontrolü
        if pd.isna(adx):
            adx = 25.0
            di_bullish = ema_bullish
    except:
        # Fallback: ATR bazlı tahmin
        atr_val = _atr(df, 14).iloc[-1] / close.iloc[-1]
        adx = 30 if atr_val > 0.02 else 20
        di_bullish = ema_bullish  # Fallback: EMA'ya güven
    
    # ✅ v52: ADX eşiği 30 → 25 (daha fazla trend tespiti)
    if adx_threshold is None:
        try:
            adx_threshold = float(st.session_state.get("adx_threshold", 25))
        except:
            adx_threshold = 25.0
    
    # ✅ v52: Hibrit rejim belirleme (EMA + DI uyumu gerekli)
    if adx > adx_threshold:
        # EMA ve DI uyumlu mu?
        if ema_bullish and di_bullish:
            regime = "bull"
        elif not ema_bullish and not di_bullish:
            regime = "bear"
        else:
            # Çelişki var - güvenli tarafta kal
            regime = "range"
    else:
        regime = "range"
    
    if return_adx:
        return regime, float(adx)
    return regime

def get_interval_thresholds(interval: str, regime: str = "range") -> tuple:
    """
    ✅ v4: Bar aralığı ve rejime göre optimize edilmiş threshold'ları döndür
    
    Returns:
        (buy_thr, sell_thr, train_bars)
    """
    # Base threshold'lar (interval'e göre)
    base = INTERVAL_THRESHOLDS.get(interval, INTERVAL_THRESHOLDS.get("15m"))
    buy_thr = base["buy_thr"]
    sell_thr = base["sell_thr"]
    train_bars = base["train_bars"]
    
    # Rejime göre ayarlama
    adj = REGIME_ADJUSTMENTS.get(regime, REGIME_ADJUSTMENTS["range"])
    buy_thr = max(0.50, min(0.98, buy_thr + adj["buy_adj"]))
    sell_thr = max(0.30, min(0.70, sell_thr + adj["sell_adj"]))
    
    return buy_thr, sell_thr, train_bars

@st.cache_resource(show_spinner=False)
def _get_base_ai_model(seed: int = 42):
    if XGBClassifier is None: return None
    return XGBClassifier(
        n_estimators=100, max_depth=4, learning_rate=0.1,
        eval_metric='logloss', random_state=seed, n_jobs=-1
    )

@st.cache_resource(show_spinner=False, ttl=43200)  # 12 saat cache - retrain interval ile eşleşik
def _train_ai_model(_model_id: str, _data_hash: str):
    """
    ✅ DÜZELTİLMİŞ: Hash-free önbellekleme + veri değişikliği kontrolü
    
    model_id formatı: "symbol_interval_trainbars_mode" (örn: "BTCUSDT_1h_1200_Normal")
    data_hash: Eğitim verisinin değişip değişmediğini kontrol için hash
    
    Gerçek eğitim verileri global store'dan okunur, böylece her refresh'te
    büyük DataFrame'ler hash'lenmez AMA veri değişirse model yeniden eğitilir!
    """
    # Global store'dan eğitim verilerini al
    with _global_training_data_lock:
        training_data = _GLOBAL_DATA_STORE.get("ai_training_data", {})
        if _model_id not in training_data:
            _append_log_txt(f"HATA: {_model_id} için eğitim verisi bulunamadı!")
            return None
        
        X_train = training_data[_model_id]["X_train"]
        y_train = training_data[_model_id]["y_train"]
        symbol = training_data[_model_id]["symbol"]
    
    model = _get_base_ai_model()
    if model is None: 
        return None
    
    try:
        model.fit(X_train, y_train)
        _append_log_txt(f"AI: {symbol} için model başarıyla yeniden eğitildi. (Cache TTL: 900s) [Hash: {_data_hash[:8]}...]")
        return model
    except Exception as e:
        _append_log_txt(f"HATA: AI model eğitim hatası: {e}")
        return None


# ═══════════════════════════════════════════════════════════════════════════════
# ✅ v52 YENİ: Triple Barrier Labeling (Better Labeling)
# ═══════════════════════════════════════════════════════════════════════════════
def get_triple_barrier_labels(df: pd.DataFrame, tp_mult: float = 1.5, sl_mult: float = 1.0, max_bars: int = 10) -> pd.Series:
    """
    Triple Barrier Method ile label oluştur.
    
    Her bar için gelecek max_bars içinde:
    - TP'ye (ATR * tp_mult) ulaştı → 1 (Başarılı BUY olurdu)
    - SL'ye (ATR * sl_mult) ulaştı → 0 (Başarısız BUY olurdu)
    - Zaman doldu → Son kapanışa göre karar
    
    Args:
        df: OHLCV DataFrame (atr kolonu olmalı veya hesaplanacak)
        tp_mult: Take Profit için ATR çarpanı (default: 1.5)
        sl_mult: Stop Loss için ATR çarpanı (default: 1.0)
        max_bars: Maksimum bekleme süresi (bar sayısı)
    
    Returns:
        pd.Series: 1 (AL), 0 (ALMA), NaN (hesaplanamadı)
    
    R:R Oranı: tp_mult / sl_mult = 1.5 / 1.0 = 1.5:1
    """
    # ATR hesapla (yoksa)
    if 'atr' not in df.columns:
        high = df['high'].astype(float)
        low = df['low'].astype(float)
        close = df['close'].astype(float)
        
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(14).mean()
    else:
        atr = df['atr']
    
    close = df['close'].astype(float)
    high = df['high'].astype(float)
    low = df['low'].astype(float)
    
    labels = pd.Series(index=df.index, dtype=float)
    
    for idx in range(len(df) - max_bars):
        entry_price = close.iloc[idx]
        current_atr = atr.iloc[idx]
        
        if pd.isna(current_atr) or current_atr <= 0:
            labels.iloc[idx] = np.nan
            continue
        
        tp_price = entry_price + (current_atr * tp_mult)
        sl_price = entry_price - (current_atr * sl_mult)
        
        label = None
        
        # Gelecek barlara bak
        for i in range(1, max_bars + 1):
            future_idx = idx + i
            if future_idx >= len(df):
                break
            
            future_high = high.iloc[future_idx]
            future_low = low.iloc[future_idx]
            
            # TP'ye ulaştı mı? (önce TP kontrol - optimistik)
            if future_high >= tp_price:
                label = 1
                break
            
            # SL'ye ulaştı mı?
            if future_low <= sl_price:
                label = 0
                break
        
        # Zaman bariyeri - hiçbirine ulaşmadıysa son kapanışa göre
        if label is None:
            final_idx = min(idx + max_bars, len(df) - 1)
            final_close = close.iloc[final_idx]
            label = 1 if final_close > entry_price else 0
        
        labels.iloc[idx] = label
    
    return labels


def ai_predict_for(symbol: str, interval: str, df_src: pd.DataFrame, train_bars: int, thr: float, ai_train_mode: str, intrabar: bool = False):
    """
    AI p_up hesaplama fonksiyonu.
    
    Args:
        intrabar: False (default) = Sadece kapanmış barlara bak (stabil, flip-flop yok)
                  True = Açık bar da dahil (hızlı tepki, ama sinyal değişebilir)
    """
    MIN_BARS_FOR_FEATURES = 55
    # Varsayılan eşikleri (fallback için) burada tanımla
    DEFAULT_BUY_THR, DEFAULT_SELL_THR = 0.55, 0.45
    
    # ✅ v17: UI'dan seçilen RSI yöntemini al
    try:
        rsi_method = st.session_state.get("rsi_method", "sma")
    except:
        rsi_method = "sma"

    if XGBClassifier is None:
        idx = df_src.index; return (pd.Series(0.5, index=idx), pd.Series(False, index=idx), pd.Series(False, index=idx), DEFAULT_BUY_THR, DEFAULT_SELL_THR, "disabled")
    
    df = df_src[["open","high","low","close","volume"]].copy()
    if len(df) < MIN_BARS_FOR_FEATURES:
        _append_log_txt(f"UYARI: {symbol} için yetersiz kline verisi ({len(df)} bar < {MIN_BARS_FOR_FEATURES} bar). AI atlanıyor.")
        idx = df.index; return (pd.Series(0.5, index=idx), pd.Series(False, index=idx), pd.Series(False, index=idx), DEFAULT_BUY_THR, DEFAULT_SELL_THR, "insufficient_bars")
    
    # ✅ v10.34: Thread-safe global cache kullan
    # Cache key: symbol + interval + son bar timestamp + son bar close (intrabar için) + intrabar flag
    last_bar_time = str(df.index[-1])
    last_bar_close = f"{df['close'].iloc[-1]:.8f}" if intrabar else ""  # Intrabar'da fiyat değişir
    cache_key = f"{symbol}_{interval}_{last_bar_time}_{last_bar_close}_{intrabar}"
    
    cache_ttl = _get_ai_prediction_ttl(interval, intrabar)
    now = time.time()
    
    # ✅ v10.34: Thread-safe global cache kontrolü
    with _AI_PREDICTION_CACHE_LOCK:
        if cache_key in _AI_PREDICTION_CACHE["data"]:
            cache_time = _AI_PREDICTION_CACHE["time"].get(cache_key, 0)
            if now - cache_time < cache_ttl:
                # Cache hit! Direkt döndür
                return _AI_PREDICTION_CACHE["data"][cache_key]
    
    # Cache miss - hesapla
    # ✅ v10.18: Intrabar seçeneğine göre açık barı dahil et veya etme
    if intrabar:
        # Açık bar dahil - canlı fiyatla hesapla (flip-flop riski var)
        df_predict = df.copy()
        df_train = df.iloc[:-1].copy()  # Eğitim için son barı hariç tut
    else:
        # Sadece kapanmış barlar - stabil (varsayılan)
        df_predict = df.iloc[:-1].copy()  # Son bar (açık bar) hariç
        df_train = df_predict.iloc[:-1].copy()  # Eğitim için son kapanmış barı da hariç tut
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ✅ v52 YENİ: Triple Barrier Labeling (Better Labeling)
    # ═══════════════════════════════════════════════════════════════════════════
    # Interval'e göre max_bars (bekleme süresi) ayarla
    MAX_BARS_MAP = {
        "1m": 15,   # 15 dakika
        "5m": 10,   # 50 dakika
        "15m": 8,   # 2 saat
        "1h": 6,    # 6 saat
        "4h": 5,    # 20 saat
        "1d": 3,    # 3 gün
    }
    max_bars = MAX_BARS_MAP.get(interval, 10)
    
    # Triple Barrier ile label oluştur
    # TP: 1.5 ATR, SL: 1.0 ATR → R:R = 1.5:1
    y = get_triple_barrier_labels(df_train, tp_mult=1.5, sl_mult=1.0, max_bars=max_bars)
    # ✅ v17: UI'dan seçilen RSI yöntemini kullan
    X = make_features(df_train, rsi_method=rsi_method); valid_mask = (~X.isna().any(axis=1)) & (~y.isna())
    X = X[valid_mask]; y = y[valid_mask]

    MODE_MIN_BARS = {
        "Yüksek Risk (120 Bar)": 120, "Riskli (300 Bar)": 300,
        "Normal (600 Bar)": 600, "Güvenli (1200 Bar)": 1200
    }
    min_bars_required = MODE_MIN_BARS.get(ai_train_mode, 300) 

    if len(X) < min_bars_required:
        _append_log_txt(f"UYARI: {symbol} için eğitim verisi yetersiz ({len(X)} bar < Gerekli Min: {min_bars_required} bar [{ai_train_mode}]). AI atlanıyor.")
        idx = df_src.index; return (pd.Series(0.5, index=idx), pd.Series(False, index=idx), pd.Series(False, index=idx), DEFAULT_BUY_THR, DEFAULT_SELL_THR, "insufficient_training")
    
    X_train = X.iloc[-train_bars:]; y_train = y.iloc[-train_bars:]
    
    # Model ID oluştur (hash-free önbellekleme için)
    model_id = f"{symbol}_{interval}_{train_bars}_{ai_train_mode.replace(' ', '_')}"
    
    # ✅ FIX 6: AI MODEL RETRAIN - Check if retrain needed (every 12 hours)
    # ✅ v10.15 FIX: _AI_TRAIN_TIMES kullan (persist ediyor)
    current_time = time.time()
    retrain_interval = 12 * 3600  # 12 hours
    force_retrain = False
    
    last_train_time = _AI_TRAIN_TIMES.get(symbol, 0)
    if current_time - last_train_time > retrain_interval:
        force_retrain = True
        _AI_TRAIN_TIMES[symbol] = current_time
        # ✅ v10.37 FIX: İlk çalışmada daha anlamlı log mesajı
        if last_train_time == 0:
            _append_log_txt(f"🔄 AI Model Retrain: {symbol} (ilk eğitim - yeni session)")
        else:
            _append_log_txt(f"🔄 AI Model Retrain: {symbol} (12h cycle, last: {(current_time-last_train_time)/3600:.1f}h ago)")
    
    # ✅ DÜZELTİLMİŞ: Veri değişikliğini tespit etmek için hafif hash oluştur
    # Sadece son 30 satırın hash'ini al (performans için)
    data_sample = pd.concat([
        X_train.tail(50).reset_index(drop=True), 
        y_train.tail(50).reset_index(drop=True)
    ], axis=1)
    data_hash = hashlib.md5(data_sample.to_json().encode()).hexdigest()
    
    # Force retrain ise hash'i değiştir (cache miss için)
    if force_retrain:
        data_hash = f"{data_hash}_retrain_{int(current_time)}"
    
    # Eğitim verilerini global store'a kaydet (her refresh'te hash'lenmemesi için)
    with _global_training_data_lock:
        if "ai_training_data" not in _GLOBAL_DATA_STORE:
            _GLOBAL_DATA_STORE["ai_training_data"] = {}
        
        _GLOBAL_DATA_STORE["ai_training_data"][model_id] = {
            "X_train": X_train,
            "y_train": y_train,
            "symbol": symbol,
            "last_update": time.time(),
            "data_hash": data_hash  # Hash'i de kaydet
        }
    
    # ✅ DÜZELTİLMİŞ: Model'i ID + data_hash ile çağır 
    # (veri değişirse farklı hash → cache miss → yeni model eğitimi!)
    model = _train_ai_model(model_id, data_hash)

    # ... (model = _train_ai_model(...) satırından hemen sonra) ...
    if model is None:
        idx = df_src.index; return (pd.Series(0.5, index=idx), pd.Series(False, index=idx), pd.Series(False, index=idx), DEFAULT_BUY_THR, DEFAULT_SELL_THR, "model_failed")
    try:
        # ✅ v10.18: df_predict kullan (intrabar=False ise son bar hariç)
        # ✅ v17: UI'dan seçilen RSI yöntemini kullan
        p_up = pd.Series(model.predict_proba(make_features(df_predict, rsi_method=rsi_method).fillna(0.0))[:,1], index=df_predict.index)

        # --- YENİ: Ayarları global store'dan güvenli oku ---
        # --- v10 FIX: Session state öncelikli okuma ---
        with _global_settings_lock:
            bot_settings = _GLOBAL_DATA_STORE.get("settings", {})
            ai_thr_mode = st.session_state.get("ai_thr_mode") or bot_settings.get("ai_thr_mode", "Otomatik (ADX/EMA/ATR)")
            # Session state öncelikli, yoksa global store, yoksa varsayılan
            ai_buy_thr_val = st.session_state.get("ai_buy_thr") or bot_settings.get("ai_buy_thr", 0.80)
            ai_sell_thr_val = st.session_state.get("ai_sell_thr") or bot_settings.get("ai_sell_thr", 0.70)
       
        # --- Değişiklik sonu ---
        
        # ✅ v12.1 FIX: Manuel modda da rejim tespiti yap (ADX eşiği + regime filter için)
        regime = detect_market_regime(df_predict)
        
        if str(ai_thr_mode).startswith("Otomatik"):
            # ✅ v4: Bar aralığı + rejime göre optimize edilmiş threshold'lar
            _buy_thr, _sell_thr, _ = get_interval_thresholds(interval, regime)  # train_bars burada kullanılmıyor
        else:
            # Manuel mod: Kullanıcının belirlediği eşikler kullanılır, ama rejim tespiti yapılır
            _buy_thr  = float(ai_buy_thr_val)
            _sell_thr = float(ai_sell_thr_val)
            
        buy  = p_up >= _buy_thr
        sell = p_up <= _sell_thr
        
        # ✅ v10.34: Sonucu thread-safe global cache'e kaydet
        result = (p_up.astype(float), buy.astype(bool), sell.astype(bool), _buy_thr, _sell_thr, regime)
        with _AI_PREDICTION_CACHE_LOCK:
            _AI_PREDICTION_CACHE["data"][cache_key] = result
            _AI_PREDICTION_CACHE["time"][cache_key] = time.time()
            # Cache temizliği: 100'den fazla entry varsa en eski yarısını sil
            if len(_AI_PREDICTION_CACHE["data"]) > 100:
                sorted_keys = sorted(_AI_PREDICTION_CACHE["time"].items(), key=lambda x: x[1])
                for k, _ in sorted_keys[:50]:
                    _AI_PREDICTION_CACHE["data"].pop(k, None)
                    _AI_PREDICTION_CACHE["time"].pop(k, None)
        
        return result
    except Exception as e:
        _append_log_txt(f"HATA: AI model tahmin hatası (cache sonrası): {e}")
        idx = df_src.index; return (pd.Series(0.5, index=idx), pd.Series(False, index=idx), pd.Series(False, index=idx), DEFAULT_BUY_THR, DEFAULT_SELL_THR, "error")


# ═══════════════════════════════════════════════════════════════════════════════
# 🔮 SHADOW TRADING - Fonksiyonlar
# ═══════════════════════════════════════════════════════════════════════════════

def init_shadow_trades_db():
    """Shadow trades tablosunu oluştur (yoksa)"""
    try:
        conn = sqlite3.connect("atlas_trades.db")
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS shadow_trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                symbol TEXT NOT NULL,
                block_type TEXT NOT NULL,
                entry_price REAL NOT NULL,
                sl_price REAL NOT NULL,
                tp_price REAL NOT NULL,
                score INTEGER,
                block_reason TEXT,
                status TEXT DEFAULT 'OPEN',
                close_price REAL,
                close_timestamp TEXT,
                pnl_pct REAL
            )
        """)
        conn.commit()
        conn.close()
    except Exception as e:
        pass  # Sessizce devam et


def _is_shadow_trading_enabled() -> bool:
    """
    ✅ v53.52: Shadow trading aktif mi kontrol et
    Hem st.session_state hem global_settings'ten okur (thread-safe)
    """
    # Önce session_state dene (UI thread'inde çalışır)
    try:
        return st.session_state.get("shadow_trading_enabled", True)
    except:
        pass
    
    # Session_state başarısızsa global_settings'ten oku
    try:
        with _global_settings_lock:
            return _GLOBAL_DATA_STORE.get("settings", {}).get("shadow_trading_enabled", True)
    except:
        pass
    
    return True  # Default True


def log_shadow_trade(symbol: str, entry_price: float, block_type: str, 
                     block_reason: str, score: int, sl_pct: float = 3.0, tp_pct: float = 5.0):
    """
    Block olduğunda shadow trade kaydı oluştur
    
    ✅ v53.46 FIX: Duplicate kontrolü eklendi - aynı sembol+block için son 5 dk içinde
    OPEN kayıt varsa tekrar ekleme yapılmaz
    
    ✅ v53.52 FIX: EXIT_* block türleri bu fonksiyonla kaydedilmemeli!
    EXIT block'ları close_shadow_trade_by_exit() kullanmalı.
    
    Args:
        symbol: Coin sembolü (BTCUSDT)
        entry_price: Block anındaki fiyat
        block_type: DIV_BLOCK, VOL_BLOCK, STM_BLOCK, CANDLE_BLOCK, MOM_BLOCK
        block_reason: Tam block nedeni
        score: O anki skor
        sl_pct: Stop Loss yüzdesi (varsayılan 3%)
        tp_pct: Take Profit yüzdesi (varsayılan 5%)
    """
    try:
        from datetime import datetime, timedelta
        
        # ✅ v53.52: EXIT_* block türleri buraya gelmemeli - close fonksiyonunu kullan
        if block_type.startswith("EXIT_"):
            close_shadow_trade_by_exit(symbol, entry_price, block_type, block_reason, score)
            return
        
        conn = sqlite3.connect("atlas_trades.db")
        cursor = conn.cursor()
        
        # ✅ v53.46: Duplicate kontrolü - son 5 dakika içinde aynı sembol+block varsa atla
        cutoff_time = (datetime.now() - timedelta(minutes=5)).isoformat()
        cursor.execute("""
            SELECT COUNT(*) FROM shadow_trades 
            WHERE symbol = ? AND block_type = ? AND status = 'OPEN' AND timestamp > ?
        """, (symbol, block_type, cutoff_time))
        
        existing_count = cursor.fetchone()[0]
        if existing_count > 0:
            conn.close()
            return  # Duplicate - kaydetme
        
        sl_price = entry_price * (1 - sl_pct / 100)
        tp_price = entry_price * (1 + tp_pct / 100)
        
        cursor.execute("""
            INSERT INTO shadow_trades 
            (timestamp, symbol, block_type, entry_price, sl_price, tp_price, score, block_reason, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'OPEN')
        """, (
            datetime.now().isoformat(),
            symbol,
            block_type,
            entry_price,
            sl_price,
            tp_price,
            score,
            block_reason
        ))
        
        conn.commit()
        conn.close()
    except Exception as e:
        # ✅ v53.66: %1 örneklemeli hata loglama
        if random.random() < 0.01:
            _append_log_txt(f"⚠️ SHADOW LOG ERROR: {type(e).__name__}: {str(e)[:100]}")


def close_shadow_trade_by_exit(symbol: str, exit_price: float, exit_block_type: str, 
                                exit_reason: str, exit_score: int):
    """
    ✅ v53.52 YENİ: EXIT block geldiğinde mevcut OPEN shadow trade'i kapat
    
    EXIT sinyali engellendiğinde:
    - O sembol için OPEN kayıt varsa → CLOSED_BY_EXIT_BLOCK olarak kapat
    - OPEN kayıt yoksa → Yeni EXIT_MISSED kayıt oluştur (pozisyon yokken exit geldi)
    
    Args:
        symbol: Coin sembolü
        exit_price: EXIT block anındaki fiyat
        exit_block_type: EXIT_CANDLE_BLOCK, EXIT_DIV_BLOCK, EXIT_VOL_BLOCK, EXIT_STM_BLOCK
        exit_reason: Exit block nedeni
        exit_score: O anki skor
    """
    try:
        from datetime import datetime
        
        conn = sqlite3.connect("atlas_trades.db")
        cursor = conn.cursor()
        
        # O sembol için en eski OPEN kaydı bul (FIFO - ilk giren ilk çıkar)
        cursor.execute("""
            SELECT id, entry_price, timestamp 
            FROM shadow_trades 
            WHERE symbol = ? AND status = 'OPEN' AND block_type NOT LIKE 'EXIT_%'
            ORDER BY timestamp ASC
            LIMIT 1
        """, (symbol,))
        
        open_trade = cursor.fetchone()
        
        if open_trade:
            # Mevcut OPEN kaydı kapat
            trade_id, entry_price, entry_timestamp = open_trade
            pnl_pct = (exit_price - entry_price) / entry_price * 100
            
            # Karar: PnL > 0 ise EXIT block YANLIŞ (kâr kaçtı), PnL < 0 ise EXIT block DOĞRU (kayıptan korundu)
            status = "CLOSED_EXIT_WRONG" if pnl_pct > 0 else "CLOSED_EXIT_RIGHT"
            
            cursor.execute("""
                UPDATE shadow_trades 
                SET status = ?, close_price = ?, close_timestamp = ?, pnl_pct = ?
                WHERE id = ?
            """, (status, exit_price, datetime.now().isoformat(), pnl_pct, trade_id))
            
            _append_log_txt(f"🔮 SHADOW CLOSE: {symbol} {status} PnL={pnl_pct:+.2f}% (Entry:{entry_price:.4f} → Exit:{exit_price:.4f})")
        else:
            # OPEN kayıt yok - EXIT_MISSED olarak kaydet (sadece log amaçlı, istatistik dışı)
            # Bu durum: Pozisyon yokken EXIT sinyali gelmiş = görmezden gel
            pass
        
        conn.commit()
        conn.close()
    except Exception as e:
        # ✅ v53.66: %1 örneklemeli hata loglama
        if random.random() < 0.01:
            _append_log_txt(f"⚠️ SHADOW CLOSE ERROR: {type(e).__name__}: {str(e)[:100]}")


def update_shadow_trades(current_prices: dict):
    """
    Açık shadow trade'leri kontrol et ve güncelle
    
    Args:
        current_prices: {symbol: price} dictionary
    """
    try:
        from datetime import datetime, timedelta
        
        conn = sqlite3.connect("atlas_trades.db")
        cursor = conn.cursor()
        
        # Açık shadow trade'leri al
        # ✅ v53.66 FIX: block_type eklendi - EXIT block'lar için ters mantık gerekli
        cursor.execute("SELECT id, symbol, entry_price, sl_price, tp_price, timestamp, block_type FROM shadow_trades WHERE status = 'OPEN'")
        open_trades = cursor.fetchall()
        
        now = datetime.now()
        
        for trade in open_trades:
            trade_id, symbol, entry_price, sl_price, tp_price, timestamp_str, block_type = trade
            is_exit_block = block_type.startswith("EXIT_") if block_type else False
            
            # Fiyat kontrolü
            current_price = current_prices.get(symbol)
            if current_price is None:
                continue
            
            status = None
            pnl_pct = None
            
            # ✅ v53.66 FIX: EXIT block için mantık TERS!
            # ENTER block: Fiyat düştü → LOSER (block doğru, girmeseydik iyi oldu)
            # EXIT block: Fiyat düştü → WINNER (block YANLIŞ, çıksaydık iyi olurdu)
            
            if is_exit_block:
                # EXIT BLOCK mantığı (ters)
                # Block EXIT'i engelledi, pozisyonda kaldık
                if current_price <= sl_price:
                    # Fiyat düştü = Çıksaydık iyi olurdu = Block YANLIŞ
                    status = "WINNER"  # Ters: fırsat kaçtı (çıkış fırsatı)
                    pnl_pct = (sl_price - entry_price) / entry_price * 100
                elif current_price >= tp_price:
                    # Fiyat yükseldi = Çıkmasak iyi oldu = Block DOĞRU
                    status = "LOSER"  # Ters: block doğru karar vermiş
                    pnl_pct = (tp_price - entry_price) / entry_price * 100
                else:
                    # Timeout kontrolü (48 saat)
                    try:
                        trade_time = datetime.fromisoformat(timestamp_str)
                        if now - trade_time > timedelta(hours=48):
                            status = "TIMEOUT"
                            pnl_pct = (current_price - entry_price) / entry_price * 100
                    except:
                        pass
            else:
                # ENTER BLOCK mantığı (orijinal)
                # Block ENTER'ı engelledi, girmedik
                if current_price <= sl_price:
                    # Fiyat düştü = Girmeseydik iyi oldu = Block DOĞRU
                    status = "LOSER"
                    pnl_pct = (sl_price - entry_price) / entry_price * 100
                elif current_price >= tp_price:
                    # Fiyat yükseldi = Girseydik kâr ederdik = Block YANLIŞ
                    status = "WINNER"
                    pnl_pct = (tp_price - entry_price) / entry_price * 100
                else:
                    # Timeout kontrolü (48 saat)
                    try:
                        trade_time = datetime.fromisoformat(timestamp_str)
                        if now - trade_time > timedelta(hours=48):
                            status = "TIMEOUT"
                            pnl_pct = (current_price - entry_price) / entry_price * 100
                    except:
                        pass
            
            # Güncelle
            if status:
                cursor.execute("""
                    UPDATE shadow_trades 
                    SET status = ?, close_price = ?, close_timestamp = ?, pnl_pct = ?
                    WHERE id = ?
                """, (status, current_price, now.isoformat(), pnl_pct, trade_id))
        
        conn.commit()
        conn.close()
    except Exception as e:
        # ✅ v53.66: %1 örneklemeli hata loglama
        if random.random() < 0.01:
            _append_log_txt(f"⚠️ SHADOW UPDATE ERROR: {type(e).__name__}: {str(e)[:100]}")


def get_shadow_trading_report() -> dict:
    """
    Shadow trading analiz raporu oluştur
    
    Returns:
        dict: {
            "total": int,
            "open": int,
            "by_block_type": {
                "DIV_BLOCK": {"count": 10, "winner": 2, "loser": 7, "timeout": 1, "accuracy": 0.70},
                ...
            },
            "overall_accuracy": float,
            "recent_trades": list
        }
    """
    report = {
        "total": 0,
        "open": 0,
        "by_block_type": {},
        "overall_accuracy": 0.0,
        "recent_trades": []
    }
    
    try:
        conn = sqlite3.connect("atlas_trades.db")
        cursor = conn.cursor()
        
        # Toplam ve açık sayısı
        cursor.execute("SELECT COUNT(*) FROM shadow_trades")
        report["total"] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM shadow_trades WHERE status = 'OPEN'")
        report["open"] = cursor.fetchone()[0]
        
        # Block tipine göre analiz
        # ✅ v53.66 FIX: CLOSED_EXIT_WRONG/RIGHT statüleri eklendi
        cursor.execute("""
            SELECT 
                block_type,
                COUNT(*) as total,
                SUM(CASE WHEN status IN ('WINNER', 'CLOSED_EXIT_WRONG') THEN 1 ELSE 0 END) as winners,
                SUM(CASE WHEN status IN ('LOSER', 'CLOSED_EXIT_RIGHT') THEN 1 ELSE 0 END) as losers,
                SUM(CASE WHEN status = 'TIMEOUT' THEN 1 ELSE 0 END) as timeouts
            FROM shadow_trades 
            WHERE status != 'OPEN'
            GROUP BY block_type
        """)
        
        total_closed = 0
        total_losers = 0
        
        for row in cursor.fetchall():
            block_type, count, winners, losers, timeouts = row
            closed = winners + losers + timeouts
            accuracy = losers / closed if closed > 0 else 0  # LOSER = doğru block
            
            report["by_block_type"][block_type] = {
                "count": count,
                "winner": winners,
                "loser": losers,
                "timeout": timeouts,
                "accuracy": round(accuracy, 3)
            }
            
            total_closed += closed
            total_losers += losers
        
        # Genel doğruluk
        report["overall_accuracy"] = round(total_losers / total_closed, 3) if total_closed > 0 else 0
        
        # Son 20 trade
        cursor.execute("""
            SELECT timestamp, symbol, block_type, entry_price, status, pnl_pct
            FROM shadow_trades 
            ORDER BY timestamp DESC 
            LIMIT 20
        """)
        
        for row in cursor.fetchall():
            report["recent_trades"].append({
                "timestamp": row[0],
                "symbol": row[1],
                "block_type": row[2],
                "entry_price": row[3],
                "status": row[4],
                "pnl_pct": row[5]
            })
        
        conn.close()
    except Exception as e:
        # ✅ v53.66: %1 örneklemeli hata loglama
        if random.random() < 0.01:
            _append_log_txt(f"⚠️ SHADOW REPORT ERROR: {type(e).__name__}: {str(e)[:100]}")
    
    return report


def cleanup_old_shadow_trades(days: int = 30):
    """Eski shadow trade kayıtlarını temizle"""
    try:
        from datetime import datetime, timedelta
        
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        
        conn = sqlite3.connect("atlas_trades.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM shadow_trades WHERE timestamp < ? AND status != 'OPEN'", (cutoff,))
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        
        return deleted
    except:
        return 0


# Shadow trades tablosunu başlangıçta oluştur
init_shadow_trades_db()


# ═══════════════════════════════════════════════════════════════════════════════
# ✅ v53 YENİ: ATLAS MTF SKOR MOTORU (EMA + BOLL + RSI + Hacim + DMI/ADX)
# ═══════════════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════════════
# ✅ v91 YENİ: FLAG_EXIT SİSTEMİ
# Mantık: Gaz pedalı - BUY sinyali + filtreler varsa devam, yoksa çık
# ═══════════════════════════════════════════════════════════════════════════

def get_flag_exit_state(symbol: str) -> dict:
    """FLAG_EXIT state'ini al"""
    with _global_settings_lock:
        return _GLOBAL_DATA_STORE.get("flag_exit_state", {}).get(symbol, {})

def init_flag_exit_state(symbol: str):
    """Pozisyon açıldığında FLAG_EXIT state'ini başlat"""
    try:
        with _global_settings_lock:
            if "flag_exit_state" not in _GLOBAL_DATA_STORE:
                _GLOBAL_DATA_STORE["flag_exit_state"] = {}
            
            _GLOBAL_DATA_STORE["flag_exit_state"][symbol] = {
                "entry_time": time.time(),
                "false_count": 0,
                "last_check_time": 0
            }
    except Exception as e:
        _append_log_txt(f"⚠️ FLAG_EXIT init hatası: {e}")

def clear_flag_exit_state(symbol: str):
    """Pozisyon kapandığında FLAG_EXIT state'ini temizle"""
    try:
        with _global_settings_lock:
            flag_state = _GLOBAL_DATA_STORE.get("flag_exit_state", {})
            if symbol in flag_state:
                del flag_state[symbol]
                _GLOBAL_DATA_STORE["flag_exit_state"] = flag_state
    except Exception as e:
        _append_log_txt(f"⚠️ FLAG_EXIT clear hatası: {e}")

def check_flag_exit(
    symbol: str,
    score_result: dict,
    df_1h: pd.DataFrame = None,  # ✅ v94: KULLANILMIYOR - geriye uyumluluk için
    df_15m: pd.DataFrame = None,  # ✅ v94: KULLANILMIYOR - geriye uyumluluk için
    settings: dict = None
) -> dict:
    """
    FLAG_EXIT kontrolü - Entry ile AYNI score_result kullanır
    
    ✅ v94 FIX: df_1h ve df_15m artık KULLANILMIYOR!
    Tüm veriler score_result'tan gelir (Entry ile AYNI veri).
    Bu sayede Entry ve FLAG_EXIT her zaman AYNI sonucu verir.
    
    Mantık (Gaz Pedalı):
    - Gaza basılı (action==ENTER && score>=50 && filtreler OK) → Devam et
    - Gaz bırakıldı (herhangi bir filtre FAIL) → SELL
    
    Filtreler (Entry ile AYNI veri, AYNI TF):
    1. Score >= enter_threshold
    2. Action == ENTER veya HOLD
    3. RSI 15m >= min && <= max
    4. RSI 1h >= min
    5. RSI 4h >= min
    6. MACD Rising (1h) - score_result'tan
    7. DIV_BLOCK (1h) - score_result'tan
    8. STM_BLOCK (15m) - score_result'tan  # ✅ v94: 15m (Entry ile aynı)
    """
    try:
        if settings is None:
            settings = {}
        
        enabled = settings.get("flag_exit_enabled", False)
        enter_threshold = settings.get("enter_threshold", 50)
        rsi_15m_min = settings.get("rsi_15m_min", 35)
        rsi_15m_max = settings.get("rsi_15m_max", 95)
        rsi_1h_min = settings.get("rsi_1h_min", 65)
        rsi_4h_min = settings.get("rsi_4h_min", 35)
        div_threshold = settings.get("div_threshold", 0.20)
        stm_threshold = settings.get("stm_threshold", -1.0)
        
        result = {
            "should_exit": False,
            "exit_type": None,
            "urgency": None,
            "reasons": [],
            "details": {}
        }
        
        if not enabled:
            return result
        
        # Score Engine sonuçlarını al (Entry ile AYNI)
        action = score_result.get("action", "HOLD")
        score = score_result.get("score", 50)
        raw_data = score_result.get("raw_data", {})
        
        # RSI değerlerini al (Entry ile AYNI)
        rsi_15m = raw_data.get("15m", {}).get("rsi", 50)
        rsi_1h = raw_data.get("1h", {}).get("rsi", 50)
        rsi_4h = raw_data.get("4h", {}).get("rsi", 50)
        
        # MACD değerlerini al (1h - Entry ile AYNI)
        macd_hist_bps = raw_data.get("1h", {}).get("macd_hist_bps", 0)
        macd_hist_prev_bps = raw_data.get("1h", {}).get("macd_hist_prev_bps", 0)
        
        # FLAG_BUY HESAPLA
        buy_flag = False
        fail_reasons = []
        
        # ✅ v93 FIX: Action kontrolü düzeltildi
        # EXIT/PANIC_EXIT = Acil çıkış
        # ENTER/HOLD = Normal, filtreleri kontrol et
        
        if action in ["EXIT", "PANIC_EXIT"]:
            # Acil çıkış sinyali - hemen çık
            fail_reasons.append(f"Action={action}")
            buy_flag = False
            
        elif action in ["ENTER", "HOLD"] and score >= enter_threshold:
            # 1. RSI 15m kontrolü
            rsi_15m_ok = True
            if rsi_15m < rsi_15m_min:
                rsi_15m_ok = False
                fail_reasons.append(f"RSI15m={rsi_15m:.0f}<{rsi_15m_min}")
            if rsi_15m > rsi_15m_max:
                rsi_15m_ok = False
                fail_reasons.append(f"RSI15m={rsi_15m:.0f}>{rsi_15m_max}")
            
            # 2. RSI 1h kontrolü
            rsi_1h_ok = rsi_1h >= rsi_1h_min
            if not rsi_1h_ok:
                fail_reasons.append(f"RSI1h={rsi_1h:.0f}<{rsi_1h_min}")
            
            # 3. RSI 4h kontrolü
            rsi_4h_ok = rsi_4h >= rsi_4h_min
            if not rsi_4h_ok:
                fail_reasons.append(f"RSI4h={rsi_4h:.0f}<{rsi_4h_min}")
            
            # 4. MACD Rising kontrolü (1h - score_result'tan)
            macd_ok = True
            macd_rising_filter = settings.get("macd_rising_filter", True)
            if macd_rising_filter:
                macd_ok = (macd_hist_bps > 0) and (macd_hist_bps > macd_hist_prev_bps)
                if not macd_ok:
                    fail_reasons.append(f"MACD_DOWN({macd_hist_bps:.1f}bps)")
            
            # 5. DIV_BLOCK kontrolü (1h - score_result'tan, Entry ile AYNI)
            div_ok = True
            div_block_enabled = settings.get("div_block_enabled", True)
            if div_block_enabled:
                try:
                    v45_div = score_result.get("v45_divergence", {})
                    bearish_div = v45_div.get("bearish", 0)
                    if bearish_div >= div_threshold:
                        div_ok = False
                        fail_reasons.append(f"DIV_BLOCK({bearish_div:.0%})")
                except:
                    pass
            
            # 6. STM_BLOCK kontrolü (15m - score_result'tan, Entry ile AYNI)
            # ✅ v94 FIX: score_result.v45_stm 15m'den hesaplanıyor (Entry ile aynı TF)
            stm_ok = True
            stm_block_enabled = settings.get("stm_block_enabled", True)
            if stm_block_enabled:
                try:
                    v45_stm = score_result.get("v45_stm", {})
                    stm_direction = v45_stm.get("direction", "FLAT")
                    stm_momentum = v45_stm.get("momentum_pct", 0)
                    if stm_direction in ["DOWN", "STRONG_DOWN"] and stm_momentum <= stm_threshold:
                        stm_ok = False
                        fail_reasons.append(f"STM_BLOCK({stm_direction}, {stm_momentum:.1f}%)")
                except:
                    pass
            
            # FLAG = Tüm koşullar OK
            buy_flag = (rsi_15m_ok and rsi_1h_ok and rsi_4h_ok and macd_ok and div_ok and stm_ok)
        
        else:
            # Score düşük
            fail_reasons.append(f"Score={score:.0f}<{enter_threshold}")
        
        # ÇIKIŞ KARARI
        if not buy_flag:
            result["should_exit"] = True
            result["exit_type"] = "FLAG_EXIT"
            result["reasons"] = fail_reasons[:3]
            result["details"] = {
                "action": action,
                "score": score,
                "rsi_15m": rsi_15m,
                "rsi_1h": rsi_1h,
                "rsi_4h": rsi_4h,
                "macd_hist_bps": macd_hist_bps
            }
            
            if score < 30 or action == "PANIC_EXIT":
                result["urgency"] = "CRITICAL"
            elif score < 40 or action == "EXIT":
                result["urgency"] = "HIGH"
            else:
                result["urgency"] = "NORMAL"
        
        return result
        
    except Exception as e:
        return {
            "should_exit": False,
            "exit_type": None,
            "urgency": None,
            "reasons": [f"FLAG_EXIT Hata: {str(e)}"],
            "details": {},
            "error": str(e)
        }


# ═══════════════════════════════════════════════════════════════════════════
# ✅ v45 NEW: RSI DIVERGENCE - Leading (Öncü) Gösterge
# ═══════════════════════════════════════════════════════════════════════════
def detect_rsi_divergence_leading(close: pd.Series, rsi: pd.Series, lookback: int = 10) -> dict:
    """
    RSI Divergence tespit et (Leading/Öncü gösterge)
    
    BEARISH DIVERGENCE: Fiyat yükseliyor ama RSI düşüyor → Düşüş sinyali
    BULLISH DIVERGENCE: Fiyat düşüyor ama RSI yükseliyor → Yükseliş sinyali
    
    Args:
        close: Kapanış fiyatları
        rsi: RSI serisi
        lookback: Karşılaştırma periyodu (bar sayısı)
    
    Returns:
        dict: {
            "bearish": float (0-1),  # Bearish divergence gücü
            "bullish": float (0-1),  # Bullish divergence gücü
            "detail": str            # Açıklama
        }
    """
    result = {"bearish": 0.0, "bullish": 0.0, "detail": ""}
    
    min_bars = lookback * 2 + 5
    if len(close) < min_bars or len(rsi) < min_bars:
        return result
    
    try:
        # Period 1: [now-2*lookback : now-lookback]
        # Period 2: [now-lookback : now]
        period1_start = -2 * lookback
        period1_end = -lookback
        period2_start = -lookback
        
        # Fiyat değişimi (ortalama karşılaştırması)
        price_period1 = close.iloc[period1_start:period1_end].mean()
        price_period2 = close.iloc[period2_start:].mean()
        
        if price_period1 <= 0:
            return result
            
        price_change_pct = (price_period2 - price_period1) / price_period1 * 100
        
        # RSI değişimi
        rsi_period1 = rsi.iloc[period1_start:period1_end].mean()
        rsi_period2 = rsi.iloc[period2_start:].mean()
        rsi_change = rsi_period2 - rsi_period1
        
        # BEARISH DIVERGENCE: Fiyat yükseliyor (>1%) ama RSI düşüyor (<-3 puan)
        if price_change_pct > 1.0 and rsi_change < -3:
            strength = min(1.0, abs(rsi_change) / 15)  # 15 puan = max güç
            result["bearish"] = round(strength, 3)
            result["detail"] = f"⚠️ BEARISH DIV: Fiyat +{price_change_pct:.1f}%, RSI {rsi_change:+.1f}"
        
        # BULLISH DIVERGENCE: Fiyat düşüyor (<-1%) ama RSI yükseliyor (>+3 puan)
        elif price_change_pct < -1.0 and rsi_change > 3:
            strength = min(1.0, abs(rsi_change) / 15)
            result["bullish"] = round(strength, 3)
            result["detail"] = f"✅ BULLISH DIV: Fiyat {price_change_pct:.1f}%, RSI {rsi_change:+.1f}"
        
        else:
            result["detail"] = f"Fiyat {price_change_pct:+.1f}%, RSI {rsi_change:+.1f}"
            
    except Exception as e:
        result["detail"] = f"Hata: {e}"
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# ✅ v45 NEW: VOLUME SPIKE - Leading (Öncü) Gösterge
# ═══════════════════════════════════════════════════════════════════════════
def detect_volume_spike_leading(df: pd.DataFrame, lookback: int = 20, spike_threshold: float = 2.0) -> dict:
    """
    Volume Spike tespit et (Leading/Öncü gösterge)
    
    SATIŞ BASKISI: Yüksek hacim + Kırmızı mum → Büyük oyuncular satıyor
    ALIŞ BASKISI:  Yüksek hacim + Yeşil mum → Büyük oyuncular alıyor
    
    Args:
        df: OHLCV DataFrame
        lookback: Ortalama hesaplama periyodu
        spike_threshold: Spike eşiği (2.0 = 2x ortalama)
    
    Returns:
        dict: {
            "has_spike": bool,
            "spike_ratio": float,  # Hacim / Ortalama oranı
            "direction": str,      # "SELL_PRESSURE", "BUY_PRESSURE", "NEUTRAL"
            "strength": float,     # 0-1 arası güç
            "detail": str
        }
    """
    result = {
        "has_spike": False,
        "spike_ratio": 1.0,
        "direction": "NEUTRAL",
        "strength": 0.0,
        "detail": ""
    }
    
    if df is None or len(df) < lookback + 5:
        return result
    
    try:
        volume = df["volume"].astype(float)
        close = df["close"].astype(float)
        open_price = df["open"].astype(float)
        
        # Son bar
        last_vol = volume.iloc[-1]
        last_close = close.iloc[-1]
        last_open = open_price.iloc[-1]
        
        # Ortalama hacim (son bar hariç)
        avg_vol = volume.iloc[-(lookback+1):-1].mean()
        
        if avg_vol <= 0:
            return result
        
        # Spike oranı
        spike_ratio = last_vol / avg_vol
        result["spike_ratio"] = round(spike_ratio, 2)
        
        # Spike var mı?
        if spike_ratio >= spike_threshold:
            result["has_spike"] = True
            
            # Mum yönü
            is_green = last_close > last_open
            is_red = last_close < last_open
            
            # Güç hesapla (threshold = %0, threshold+3 = %100)
            strength = min(1.0, (spike_ratio - spike_threshold) / 3.0)
            result["strength"] = round(strength, 3)
            
            if is_red:
                result["direction"] = "SELL_PRESSURE"
                result["detail"] = f"🔴 SATIŞ BASKISI: Hacim {spike_ratio:.1f}x + Kırmızı mum"
            elif is_green:
                result["direction"] = "BUY_PRESSURE"
                result["detail"] = f"🟢 ALIŞ BASKISI: Hacim {spike_ratio:.1f}x + Yeşil mum"
            else:
                result["direction"] = "NEUTRAL"
                result["detail"] = f"⚪ SPIKE: Hacim {spike_ratio:.1f}x (Doji)"
        else:
            result["detail"] = f"Normal: {spike_ratio:.1f}x"
    
    except Exception as e:
        result["detail"] = f"Hata: {e}"
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# ✅ v45 NEW: SHORT-TERM MOMENTUM - Leading (Öncü) Gösterge
# ═══════════════════════════════════════════════════════════════════════════
def detect_short_term_momentum_leading(df: pd.DataFrame, lookback: int = 5) -> dict:
    """
    Kısa vadeli momentum tespit et (Leading/Öncü gösterge)
    
    RSI(14) 14 bar geriye bakar = YAVAŞ
    Bu fonksiyon son 3-5 bar'a bakar = HIZLI
    
    Args:
        df: OHLCV DataFrame
        lookback: Geriye bakılacak bar sayısı (3-5 önerilir)
    
    Returns:
        dict: {
            "momentum_pct": float,  # Son X bar'daki değişim %
            "direction": str,       # "STRONG_UP", "UP", "FLAT", "DOWN", "STRONG_DOWN"
            "strength": float,      # 0-1 arası güç
            "detail": str
        }
    """
    result = {
        "momentum_pct": 0.0,
        "direction": "FLAT",
        "strength": 0.0,
        "detail": ""
    }
    
    min_bars = lookback + 1
    if df is None or len(df) < min_bars:
        return result
    
    try:
        close = df["close"].astype(float)
        
        # Son bar ve X bar önceki fiyat
        current_price = close.iloc[-1]
        past_price = close.iloc[-(lookback + 1)]
        
        if past_price <= 0:
            return result
        
        # Momentum yüzdesi
        momentum_pct = (current_price - past_price) / past_price * 100
        result["momentum_pct"] = round(momentum_pct, 2)
        
        # Yön ve güç belirleme
        abs_mom = abs(momentum_pct)
        
        if momentum_pct >= 3.0:
            result["direction"] = "STRONG_UP"
            result["strength"] = min(1.0, abs_mom / 5.0)
            result["detail"] = f"🚀 GÜÇLÜ YÜKSELİŞ: {lookback} bar'da +{momentum_pct:.1f}%"
        elif momentum_pct >= 1.0:
            result["direction"] = "UP"
            result["strength"] = min(1.0, abs_mom / 5.0)
            result["detail"] = f"📈 Yükseliş: {lookback} bar'da +{momentum_pct:.1f}%"
        elif momentum_pct <= -3.0:
            result["direction"] = "STRONG_DOWN"
            result["strength"] = min(1.0, abs_mom / 5.0)
            result["detail"] = f"📉 GÜÇLÜ DÜŞÜŞ: {lookback} bar'da {momentum_pct:.1f}%"
        elif momentum_pct <= -1.0:
            result["direction"] = "DOWN"
            result["strength"] = min(1.0, abs_mom / 5.0)
            result["detail"] = f"📉 Düşüş: {lookback} bar'da {momentum_pct:.1f}%"
        else:
            result["direction"] = "FLAT"
            result["strength"] = 0.0
            result["detail"] = f"➡️ Yatay: {lookback} bar'da {momentum_pct:+.1f}%"
    
    except Exception as e:
        result["detail"] = f"Hata: {e}"
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# ✅ v74 NEW: CANDLE PATTERNS v2 - Gold Standard Edition
# Backtest v36'dan alındı - 9 pattern, tier sistemi, volume confirmation
# ═══════════════════════════════════════════════════════════════════════════
def detect_candle_patterns_v2(
    df: pd.DataFrame,
    volume_mult: float = 1.5,
    enable_volume_boost: bool = True
) -> dict:
    """
    Gold Standard Mum Formasyonları Tespit (v2)
    
    TIER 1 (En Güvenilir): THREE_BLACK_CROWS, EVENING_STAR, BEARISH_ENGULFING+Vol
    TIER 2 (Güvenilir): GRAVESTONE_DOJI, DARK_CLOUD_COVER, SHOOTING_STAR
    TIER 3 (Uyarı): BEARISH_HARAMI, HANGING_MAN, DOJI_AT_HIGH
    
    Returns:
        dict: pattern, direction, strength, tier, volume_confirmed, detail
    """
    result = {
        "pattern": "NONE",
        "direction": "NEUTRAL",
        "strength": 0.0,
        "tier": 0,
        "volume_confirmed": False,
        "detail": ""
    }
    
    if df is None or len(df) < 5:
        return result
    
    try:
        # Son 5 mum
        c0 = df.iloc[-1]
        c1 = df.iloc[-2]
        c2 = df.iloc[-3]
        c3 = df.iloc[-4]
        c4 = df.iloc[-5]
        
        # OHLCV değerleri
        o0, h0, l0, c0_close = float(c0["open"]), float(c0["high"]), float(c0["low"]), float(c0["close"])
        o1, h1, l1, c1_close = float(c1["open"]), float(c1["high"]), float(c1["low"]), float(c1["close"])
        o2, h2, l2, c2_close = float(c2["open"]), float(c2["high"]), float(c2["low"]), float(c2["close"])
        o3, h3, l3, c3_close = float(c3["open"]), float(c3["high"]), float(c3["low"]), float(c3["close"])
        c4_close = float(c4["close"])
        
        # Volume
        vol0 = float(c0.get("volume", 0)) if "volume" in c0.index else 0
        avg_vol = df["volume"].iloc[-20:].mean() if "volume" in df.columns and len(df) >= 20 else vol0
        volume_spike = vol0 > (avg_vol * volume_mult) if avg_vol > 0 else False
        
        # Mum özellikleri
        def props(o, h, l, c):
            body = abs(c - o)
            rng = h - l
            return {
                "body": body, "range": rng,
                "upper": h - max(o, c), "lower": min(o, c) - l,
                "is_green": c > o, "is_red": c < o,
                "body_ratio": body / max(rng, 0.0001)
            }
        
        curr = props(o0, h0, l0, c0_close)
        prev = props(o1, h1, l1, c1_close)
        prev2 = props(o2, h2, l2, c2_close)
        
        # ═══════════════════════════════════════════════════════════════════
        # TIER 1: THREE BLACK CROWS
        # ═══════════════════════════════════════════════════════════════════
        prev3 = props(o3, h3, l3, c3_close)
        if (curr["is_red"] and prev["is_red"] and prev2["is_red"] and
            c0_close < c1_close < c2_close and
            o0 < c1_close and o1 < c2_close and
            curr["body_ratio"] > 0.5 and prev["body_ratio"] > 0.5 and prev2["body_ratio"] > 0.5):
            strength = min(1.0, 0.85 + (0.15 if volume_spike and enable_volume_boost else 0))
            return {"pattern": "THREE_BLACK_CROWS", "direction": "BEARISH", "strength": strength,
                    "tier": 1, "volume_confirmed": volume_spike, "detail": "3 Black Crows"}
        
        # TIER 1: EVENING STAR
        if (prev2["is_green"] and prev2["body_ratio"] > 0.5 and
            prev["body_ratio"] < 0.3 and
            curr["is_red"] and curr["body_ratio"] > 0.5 and
            c0_close < (o2 + c2_close) / 2):
            gap_up = l1 > max(o2, c2_close)
            strength = 0.80 + (0.10 if gap_up else 0) + (0.10 if volume_spike and enable_volume_boost else 0)
            return {"pattern": "EVENING_STAR", "direction": "BEARISH", "strength": min(1.0, strength),
                    "tier": 1, "volume_confirmed": volume_spike, "detail": f"Evening Star Gap={gap_up}"}
        
        # TIER 1/2: BEARISH ENGULFING
        if (curr["is_red"] and prev["is_green"] and
            o0 >= c1_close and c0_close <= o1 and curr["body"] > prev["body"]):
            engulf_ratio = curr["body"] / max(prev["body"], 0.0001)
            strength = min(0.85, 0.6 + engulf_ratio * 0.1)
            if volume_spike and enable_volume_boost:
                strength = min(1.0, strength + 0.15)
            tier = 1 if volume_spike else 2
            return {"pattern": "BEARISH_ENGULFING", "direction": "BEARISH", "strength": strength,
                    "tier": tier, "volume_confirmed": volume_spike, "detail": f"Engulfing {engulf_ratio:.1f}x"}
        
        # ═══════════════════════════════════════════════════════════════════
        # TIER 2: GRAVESTONE DOJI
        # ═══════════════════════════════════════════════════════════════════
        if (curr["body_ratio"] < 0.1 and curr["upper"] > curr["range"] * 0.6 and curr["lower"] < curr["range"] * 0.1):
            strength = 0.70 + (0.15 if volume_spike and enable_volume_boost else 0)
            return {"pattern": "GRAVESTONE_DOJI", "direction": "BEARISH", "strength": min(1.0, strength),
                    "tier": 2, "volume_confirmed": volume_spike, "detail": "Gravestone Doji"}
        
        # TIER 2: DARK CLOUD COVER
        if (prev["is_green"] and curr["is_red"] and o0 > c1_close and
            c0_close < (o1 + c1_close) / 2 and c0_close > o1):
            penetration = (c1_close - c0_close) / max(prev["body"], 0.0001)
            strength = min(0.75, 0.55 + penetration * 0.1) + (0.10 if volume_spike and enable_volume_boost else 0)
            return {"pattern": "DARK_CLOUD_COVER", "direction": "BEARISH", "strength": min(1.0, strength),
                    "tier": 2, "volume_confirmed": volume_spike, "detail": f"Dark Cloud {penetration:.0%}"}
        
        # TIER 2/3: SHOOTING STAR
        upper_body_ratio = curr["upper"] / max(curr["body"], 0.0001)
        if upper_body_ratio >= 2 and curr["lower"] <= curr["body"] and curr["body_ratio"] < 0.4:
            strength = min(0.75, 0.5 + upper_body_ratio * 0.05)
            if volume_spike and enable_volume_boost:
                strength = min(1.0, strength + 0.15)
            tier = 2 if volume_spike else 3
            return {"pattern": "SHOOTING_STAR", "direction": "BEARISH", "strength": strength,
                    "tier": tier, "volume_confirmed": volume_spike, "detail": f"Shooting Star {upper_body_ratio:.1f}x"}
        
        # ═══════════════════════════════════════════════════════════════════
        # TIER 3: BEARISH HARAMI
        # ═══════════════════════════════════════════════════════════════════
        if (prev["is_green"] and curr["is_red"] and prev["body_ratio"] > 0.5 and curr["body_ratio"] < 0.5 and
            o0 < c1_close and c0_close > o1 and h0 <= h1 and l0 >= l1):
            size_ratio = prev["body"] / max(curr["body"], 0.0001)
            strength = min(0.55, 0.4 + size_ratio * 0.02) + (0.10 if volume_spike and enable_volume_boost else 0)
            return {"pattern": "BEARISH_HARAMI", "direction": "BEARISH", "strength": min(0.70, strength),
                    "tier": 3, "volume_confirmed": volume_spike, "detail": f"Harami {size_ratio:.1f}x"}
        
        # TIER 3: HANGING MAN
        uptrend = c1_close > c4_close and c1_close > c3_close
        lower_body_ratio = curr["lower"] / max(curr["body"], 0.0001)
        if uptrend and lower_body_ratio >= 2 and curr["upper"] <= curr["body"] and curr["body_ratio"] < 0.4:
            strength = min(0.55, 0.4 + lower_body_ratio * 0.03) + (0.10 if volume_spike and enable_volume_boost else 0)
            return {"pattern": "HANGING_MAN", "direction": "BEARISH", "strength": min(0.70, strength),
                    "tier": 3, "volume_confirmed": volume_spike, "detail": f"Hanging Man {lower_body_ratio:.1f}x"}
        
        # TIER 3: DOJI AT HIGH
        if curr["body_ratio"] < 0.1 and len(df) >= 20:
            recent_high = df["high"].iloc[-20:].max()
            if h0 >= recent_high * 0.995:
                strength = 0.45 + (0.10 if volume_spike and enable_volume_boost else 0)
                return {"pattern": "DOJI_AT_HIGH", "direction": "BEARISH", "strength": min(0.60, strength),
                        "tier": 3, "volume_confirmed": volume_spike, "detail": "Doji at High"}
        
        # ═══════════════════════════════════════════════════════════════════
        # BULLISH PATTERNS
        # ═══════════════════════════════════════════════════════════════════
        
        # MORNING STAR
        if (prev2["is_red"] and prev2["body_ratio"] > 0.5 and
            prev["body_ratio"] < 0.3 and
            curr["is_green"] and curr["body_ratio"] > 0.5 and
            c0_close > (o2 + c2_close) / 2):
            strength = 0.75 + (0.15 if volume_spike and enable_volume_boost else 0)
            return {"pattern": "MORNING_STAR", "direction": "BULLISH", "strength": min(1.0, strength),
                    "tier": 1, "volume_confirmed": volume_spike, "detail": "Morning Star"}
        
        # BULLISH ENGULFING
        if (curr["is_green"] and prev["is_red"] and
            o0 <= c1_close and c0_close >= o1 and curr["body"] > prev["body"]):
            engulf_ratio = curr["body"] / max(prev["body"], 0.0001)
            strength = min(0.80, 0.55 + engulf_ratio * 0.1)
            if volume_spike and enable_volume_boost:
                strength = min(1.0, strength + 0.15)
            return {"pattern": "BULLISH_ENGULFING", "direction": "BULLISH", "strength": strength,
                    "tier": 2 if volume_spike else 3, "volume_confirmed": volume_spike, 
                    "detail": f"Bullish Engulfing {engulf_ratio:.1f}x"}
        
        # HAMMER
        if lower_body_ratio >= 2 and curr["upper"] <= curr["body"] and curr["body_ratio"] < 0.4:
            strength = min(0.65, 0.45 + lower_body_ratio * 0.04)
            if volume_spike and enable_volume_boost:
                strength = min(0.80, strength + 0.10)
            return {"pattern": "HAMMER", "direction": "BULLISH", "strength": strength,
                    "tier": 3, "volume_confirmed": volume_spike, "detail": f"Hammer {lower_body_ratio:.1f}x"}
        
        return result
        
    except Exception as e:
        return result


def get_candle_block_v2(df, min_strength=0.3, min_tier=3, volume_mult=1.5, require_volume=False):
    """
    CANDLE_BLOCK v2 filtre sinyali
    
    Args:
        df: OHLCV DataFrame
        min_strength: Minimum güç eşiği (0-1)
        min_tier: Maksimum tier (1=sadece Tier 1, 2=Tier 1-2, 3=Tümü)
        volume_mult: Volume spike çarpanı
        require_volume: Sadece volume confirmed kabul et
    
    Returns:
        tuple: (block: bool, info: dict)
    """
    info = detect_candle_patterns_v2(df, volume_mult=volume_mult)
    
    if info["direction"] != "BEARISH":
        return False, info
    
    if info["tier"] > min_tier or info["tier"] == 0:
        return False, info
    
    if info["strength"] < min_strength:
        return False, info
    
    if require_volume and not info["volume_confirmed"]:
        return False, info
    
    return True, info


# ═══════════════════════════════════════════════════════════════════════════════
# CANDLE PATTERNS v1 (Original)
# ═══════════════════════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════════════════
# ✅ v45 NEW: CANDLE PATTERNS - Leading (Öncü) Gösterge
# ═══════════════════════════════════════════════════════════════════════════
def detect_candle_patterns_leading(df: pd.DataFrame) -> dict:
    """
    Mum formasyonları tespit et (Leading/Öncü gösterge)
    
    BEARISH Patterns:
    - Shooting Star: Uzun üst gölge, küçük gövde (tepe formasyonu)
    - Bearish Engulfing: Kırmızı mum önceki yeşili yutuyor
    
    BULLISH Patterns:
    - Hammer: Uzun alt gölge, küçük gövde (dip formasyonu)
    - Bullish Engulfing: Yeşil mum önceki kırmızıyı yutuyor
    
    NEUTRAL:
    - Doji: Çok küçük gövde (kararsızlık)
    
    Args:
        df: OHLCV DataFrame
    
    Returns:
        dict: {
            "pattern": str,         # Pattern adı veya "NONE"
            "direction": str,       # "BEARISH", "BULLISH", "NEUTRAL"
            "strength": float,      # 0-1 arası güç
            "detail": str
        }
    """
    result = {
        "pattern": "NONE",
        "direction": "NEUTRAL",
        "strength": 0.0,
        "detail": ""
    }
    
    if df is None or len(df) < 2:
        return result
    
    try:
        # Son 2 mum
        curr = df.iloc[-1]
        prev = df.iloc[-2]
        
        curr_open = float(curr["open"])
        curr_high = float(curr["high"])
        curr_low = float(curr["low"])
        curr_close = float(curr["close"])
        
        prev_open = float(prev["open"])
        prev_close = float(prev["close"])
        
        # Mum özellikleri
        curr_body = abs(curr_close - curr_open)
        curr_range = curr_high - curr_low
        curr_upper_shadow = curr_high - max(curr_open, curr_close)
        curr_lower_shadow = min(curr_open, curr_close) - curr_low
        
        prev_body = abs(prev_close - prev_open)
        
        curr_is_green = curr_close > curr_open
        curr_is_red = curr_close < curr_open
        prev_is_green = prev_close > prev_open
        prev_is_red = prev_close < prev_open
        
        # Body/Range oranı
        body_ratio = curr_body / max(curr_range, 0.0001)
        
        # ═══════════════════════════════════════════════════════════════════
        # BEARISH PATTERNS
        # ═══════════════════════════════════════════════════════════════════
        
        # 1. SHOOTING STAR: Uzun üst gölge (>= 2x gövde), küçük gövde
        upper_body_ratio = curr_upper_shadow / max(curr_body, 0.0001)
        if upper_body_ratio >= 2 and curr_lower_shadow <= curr_body and body_ratio < 0.4:
            result["pattern"] = "SHOOTING_STAR"
            result["direction"] = "BEARISH"
            result["strength"] = min(1.0, upper_body_ratio / 5)
            result["detail"] = f"⭐ Shooting Star: Üst gölge {upper_body_ratio:.1f}x"
            return result
        
        # 2. BEARISH ENGULFING: Kırmızı mum önceki yeşili kapsar
        if (curr_is_red and prev_is_green and
            curr_open >= prev_close and curr_close <= prev_open):
            engulf_ratio = curr_body / max(prev_body, 0.0001)
            if engulf_ratio >= 1.0:
                result["pattern"] = "BEARISH_ENGULFING"
                result["direction"] = "BEARISH"
                result["strength"] = min(1.0, engulf_ratio / 2)
                result["detail"] = f"🔴 Bearish Engulfing: {engulf_ratio:.1f}x"
                return result
        
        # ═══════════════════════════════════════════════════════════════════
        # BULLISH PATTERNS
        # ═══════════════════════════════════════════════════════════════════
        
        # 3. HAMMER: Uzun alt gölge (>= 2x gövde), küçük üst gölge
        lower_body_ratio = curr_lower_shadow / max(curr_body, 0.0001)
        if lower_body_ratio >= 2 and curr_upper_shadow <= curr_body and body_ratio < 0.4:
            result["pattern"] = "HAMMER"
            result["direction"] = "BULLISH"
            result["strength"] = min(1.0, lower_body_ratio / 5)
            result["detail"] = f"🔨 Hammer: Alt gölge {lower_body_ratio:.1f}x"
            return result
        
        # 4. BULLISH ENGULFING: Yeşil mum önceki kırmızıyı kapsar
        if (curr_is_green and prev_is_red and
            curr_open <= prev_close and curr_close >= prev_open):
            engulf_ratio = curr_body / max(prev_body, 0.0001)
            if engulf_ratio >= 1.0:
                result["pattern"] = "BULLISH_ENGULFING"
                result["direction"] = "BULLISH"
                result["strength"] = min(1.0, engulf_ratio / 2)
                result["detail"] = f"🟢 Bullish Engulfing: {engulf_ratio:.1f}x"
                return result
        
        # 5. DOJI: Çok küçük gövde (< %5)
        if body_ratio < 0.05 and curr_range > 0:
            result["pattern"] = "DOJI"
            result["direction"] = "NEUTRAL"
            result["strength"] = 0.3
            result["detail"] = f"✖️ Doji: {body_ratio:.1%}"
            return result
        
        # Pattern bulunamadı
        result["detail"] = "Normal"
        
    except Exception as e:
        result["detail"] = f"Hata: {e}"
    
    return result


def _clamp(x: float) -> float:
    """Değeri 0-1 arasına sıkıştır"""
    return min(1.0, max(0.0, x))


def _ema(series: pd.Series, length: int) -> pd.Series:
    """EMA hesapla"""
    return series.ewm(span=length, adjust=False).mean()


def _sma(series: pd.Series, length: int) -> pd.Series:
    """SMA hesapla"""
    return series.rolling(window=length).mean()


def _bollinger_bands(series: pd.Series, length: int = 20, std_mult: float = 2.0):
    """Bollinger Bantları hesapla"""
    mid = _sma(series, length)
    std = series.rolling(window=length).std()
    upper = mid + (std * std_mult)
    lower = mid - (std * std_mult)
    return mid, upper, lower


def _dmi_adx(df: pd.DataFrame, length: int = 14):
    """DMI ve ADX hesapla (Wilder smoothing)"""
    high = df["high"].astype(float)
    low = df["low"].astype(float)
    close = df["close"].astype(float)
    
    # True Range
    tr1 = high - low
    tr2 = (high - close.shift(1)).abs()
    tr3 = (low - close.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    
    # Directional Movement
    plus_dm = high.diff()
    minus_dm = -low.diff()
    
    plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
    minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0)
    
    # Smoothed TR and DMs (Wilder smoothing)
    alpha = 1.0 / length
    atr_smooth = tr.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
    plus_dm_smooth = plus_dm.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
    minus_dm_smooth = minus_dm.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
    
    # DI values
    plus_di = 100 * plus_dm_smooth / (atr_smooth + 1e-12)
    minus_di = 100 * minus_dm_smooth / (atr_smooth + 1e-12)
    
    # DX and ADX
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di + 1e-12)
    adx_val = dx.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
    
    return plus_di, minus_di, adx_val


def _calculate_tf_score_parts(df: pd.DataFrame, 
                              ema_fast_len: int = 9, 
                              ema_slow_len: int = 21,
                              bb_len: int = 20, 
                              bb_std: float = 2.0,
                              rsi_len: int = 14, 
                              vol_ma_len: int = 20, 
                              dmi_len: int = 14,
                              rsi_method: str = "ema",
                              min_bars: int = 50) -> Optional[Dict]:
    """
    Tek TF için tüm skor parçalarını hesapla
    
    Args:
        rsi_method: "wilder" (TradingView uyumlu), "ema", "sma"
        min_bars: Minimum bar sayısı (v27: UI'den ayarlanabilir)
    """
    if df is None or len(df) < min_bars:
        return None
    
    try:
        close = df["close"].astype(float)
        volume = df["volume"].astype(float)
        
        # EMA hesapları
        ema_fast = _ema(close, ema_fast_len)
        ema_slow = _ema(close, ema_slow_len)
        
        # Bollinger Bands
        bb_mid, bb_up, bb_low = _bollinger_bands(close, bb_len, bb_std)
        
        # RSI (yönteme göre)
        rsi = _rsi(close, rsi_len, method=rsi_method)
        
        # Volume
        vol_ma = _sma(volume, vol_ma_len)
        
        # DMI/ADX
        pdi, mdi, adx_val = _dmi_adx(df, dmi_len)
        
        # Son değerler
        last_close = close.iloc[-1]
        last_ema_fast = ema_fast.iloc[-1]
        last_ema_slow = ema_slow.iloc[-1]
        last_bb_mid = bb_mid.iloc[-1]
        last_bb_up = bb_up.iloc[-1]
        last_bb_low = bb_low.iloc[-1]
        last_rsi = rsi.iloc[-1]
        last_vol = volume.iloc[-1]
        last_vol_ma = vol_ma.iloc[-1]
        last_pdi = pdi.iloc[-1]
        last_mdi = mdi.iloc[-1]
        last_adx = adx_val.iloc[-1]
        
        # NaN kontrolü
        if pd.isna(last_rsi) or pd.isna(last_adx):
            return None
        
        eps = 1e-12
        
        # ═══════════════════════════════════════════════════════════════════════
        # ✅ v53 FIX: Yumuşak normalizasyonlar (binary yerine gradyan)
        # ═══════════════════════════════════════════════════════════════════════
        
        # TREND: Fiyatın EMA21'e göre pozisyonu (yumuşak geçiş)
        # Eski: 0 veya 1 (çok sert)
        # Yeni: Fiyat EMA21'in %3 üstünde → 1.0, %3 altında → 0.0, arada lineer
        ema_distance_pct = (last_close - last_ema_slow) / (last_ema_slow + eps) * 100
        trend_up = _clamp((ema_distance_pct + 3) / 6)  # -3% → 0, +3% → 1
        
        # EMA spread: EMA9 vs EMA21 mesafesi
        ema_spread_pct = (last_ema_fast - last_ema_slow) / (last_ema_slow + eps) * 100
        ema_spread = _clamp((ema_spread_pct + 2) / 4)  # -2% → 0, +2% → 1
        
        # RSI: Tam lineer (30-70 arası)
        # Eski: RSI<50 → 0 (çok sert)
        # Yeni: RSI 30 → 0.0, RSI 50 → 0.5, RSI 70 → 1.0
        rsi_bull = _clamp((last_rsi - 30) / 40)  # 30-70 arası lineer
        rsi_overheat = _clamp((last_rsi - 70) / 15)  # 70+ aşırı ısınma
        
        # Bollinger: Fiyatın band içindeki pozisyonu
        bb_range = last_bb_up - last_bb_low + eps
        bb_pos = (last_close - last_bb_low) / bb_range  # 0-1 arası (clamp yok)
        bb_strength = _clamp(bb_pos)  # Doğrudan pozisyon (alt=0, üst=1)
        bb_walk = _clamp((bb_pos - 0.5) / 0.5)  # Üst yarıda mı?
        
        # Volume: Minimum 0.3 (sıfır olmasın)
        vol_ratio = last_vol / max(last_vol_ma, eps)
        vol_boost = _clamp(0.3 + 0.7 * _clamp((vol_ratio - 0.5) / 1.5))  # 0.3-1.0 arası
        
        # DMI/ADX: Trend gücü
        adx_strength = _clamp((last_adx - 15) / 30)  # 15-45 arası (eski: 20-45)
        
        # DI Bias: Negatif değerler de katkı sağlasın
        # Eski: DI- > DI+ → 0 (bilgi kaybı)
        # Yeni: DI farkına göre 0-1 arası (0.5 = nötr)
        di_diff = last_pdi - last_mdi
        di_bias = _clamp((di_diff / 40) + 0.5)  # -20 → 0, 0 → 0.5, +20 → 1
        
        # ✅ v25 YENİ: RSI Yön ve Volume Ratio (momentum filtresi için)
        rsi_prev = rsi.iloc[-3] if len(rsi) > 3 else last_rsi
        rsi_direction = float(np.sign(last_rsi - rsi_prev))  # -1, 0, +1
        
        return {
            "trend_up": trend_up,
            "ema_spread": ema_spread,
            "rsi_bull": rsi_bull,
            "rsi_overheat": rsi_overheat,
            "bb_strength": bb_strength,
            "bb_walk": bb_walk,
            "vol_boost": vol_boost,
            "adx_strength": adx_strength,
            "di_bias": di_bias,
            "raw_rsi": float(last_rsi),
            "raw_adx": float(last_adx),
            "raw_pdi": float(last_pdi),
            "raw_mdi": float(last_mdi),
            "raw_close": float(last_close),
            "raw_ema_fast": float(last_ema_fast),
            "raw_ema_slow": float(last_ema_slow),
            # ✅ v25 YENİ
            "rsi_direction": rsi_direction,
            "vol_ratio": vol_ratio,
        }
    except Exception as e:
        if random.random() < 0.01:
            _append_log_txt(f"⚠️ TF Score hesaplama hatası: {e}")
        return None


def atlas_score_mtf(exchange: str, symbol: str,
                    w15m: float = 0.25, w1h: float = 0.40, w4h: float = 0.35,  # ✅ v74: Backtest optimal
                    enter_base: int = 50, exit_base: int = 60, panic: int = 35,  # ✅ v74: Backtest optimal
                    hold_floor: int = 60,  # ✅ v74: Backtest optimal
                    ema_fast_len: int = 9, ema_slow_len: int = 21,
                    bb_len: int = 20, bb_std: float = 2.0,
                    rsi_len: int = 14, vol_ma_len: int = 20, dmi_len: int = 14,
                    enter_rsi_15m_min: int = 35, enter_rsi_15m_max: int = 85,  # ✅ v76.1: 75→85 (daha az OVERBOUGHT engeli)
                    enter_rsi_1h_min: int = 65, enter_rsi_4h_min: int = 35,  # ✅ v74: Backtest optimal
                    exit_rsi_15m_max: int = 75, exit_rsi_1h_max: int = 65) -> Dict:
    """
    MTF ATLAS Skor Hesaplama (EMA + BOLL + RSI + Hacim + DMI/ADX)
    
    ✅ v74: Backtest v36 optimal parametreleri default olarak ayarlandı
    
    Returns:
        dict: {
            "score": 0-100,
            "action": "ENTER/HOLD/EXIT/PANIC",
            "breakdown": {...},
            "raw_data": {...},
            "p_up": 0.0-1.0  # Confluence uyumluluğu için
        }
    """
    
    # UI ayarını oku (Varsayılan True = Paribu/TV Modu)
    try:
        use_open_candle = st.session_state.get("include_open_candle", True)
        rsi_method = st.session_state.get("rsi_method", "sma")
        
        # ✅ v93 YENİ: Bar Sync Mode - kapanmış bar kullan
        # ✅ v94 FIX: Default True - Entry ve FLAG_EXIT aynı veriyi kullanır
        bar_sync_mode = st.session_state.get("bar_sync_mode", True)
        if bar_sync_mode:
            use_open_candle = False  # Kapanmış bar kullan
    except:
        use_open_candle = True
        rsi_method = "sma"
        bar_sync_mode = False
    
    # ✅ v93 UPDATE: Bar sync mode'da intrabar=False (kapanmış bar)
    intrabar_flag = not bar_sync_mode  # bar_sync=True → intrabar=False
    
    # Veri çek
    df_15m = fetch_klines(exchange, symbol, "15m", limit=300, intrabar=intrabar_flag)
    df_1h = fetch_klines(exchange, symbol, "1h", limit=300, intrabar=intrabar_flag)
    df_4h = fetch_klines(exchange, symbol, "4h", limit=300, intrabar=intrabar_flag)
    
    # Açık mum kesimi
    if not use_open_candle:
        if df_15m is not None and len(df_15m) > 1:
            df_15m = df_15m.iloc[:-1].copy()
        if df_1h is not None and len(df_1h) > 1:
            df_1h = df_1h.iloc[:-1].copy()
        if df_4h is not None and len(df_4h) > 1:
            df_4h = df_4h.iloc[:-1].copy()
    
    # Her TF için parçaları hesapla (RSI yöntemi ile)
    # ✅ v27: Minimum bar koşulları UI'den ayarlanabilir
    # ✅ v67: Backtest Uyumlu (20/20/20) eklendi
    try:
        min_bars_mode = st.session_state.get("min_bars_mode", "Standart (50/50/50)")
    except:
        min_bars_mode = "Standart (50/50/50)"
    
    if min_bars_mode == "Erken Başlangıç (30/20/10)":
        min_15m, min_1h, min_4h = 30, 20, 10
    elif min_bars_mode == "Backtest Uyumlu (20/20/20)":
        min_15m, min_1h, min_4h = 20, 20, 20
    else:  # Standart (50/50/50)
        min_15m, min_1h, min_4h = 50, 50, 50
    
    p15m = _calculate_tf_score_parts(df_15m, ema_fast_len, ema_slow_len, bb_len, bb_std, rsi_len, vol_ma_len, dmi_len, rsi_method, min_bars=min_15m)
    p1h = _calculate_tf_score_parts(df_1h, ema_fast_len, ema_slow_len, bb_len, bb_std, rsi_len, vol_ma_len, dmi_len, rsi_method, min_bars=min_1h)
    p4h = _calculate_tf_score_parts(df_4h, ema_fast_len, ema_slow_len, bb_len, bb_std, rsi_len, vol_ma_len, dmi_len, rsi_method, min_bars=min_4h)
    
    # ✅ v36 YENİ: 1h MACD Histogram hesapla (MACD Rising filtresi için)
    # ✅ v80.1 FIX: BPS (basis points) formatına çevrildi - düşük fiyatlı coinler için
    macd_hist_1h = 0.0
    macd_hist_1h_prev = 0.0
    macd_hist_1h_bps = 0.0  # ✅ v80.1: Basis points formatı
    macd_hist_1h_prev_bps = 0.0
    try:
        if df_1h is not None and len(df_1h) >= 30:
            close_1h = df_1h["close"].astype(float)
            current_price = float(close_1h.iloc[-1])
            ema12 = close_1h.ewm(span=12, adjust=False).mean()
            ema26 = close_1h.ewm(span=26, adjust=False).mean()
            macd_line = ema12 - ema26
            signal_line = macd_line.ewm(span=9, adjust=False).mean()
            histogram = macd_line - signal_line
            macd_hist_1h = float(histogram.iloc[-1]) if not pd.isna(histogram.iloc[-1]) else 0.0
            macd_hist_1h_prev = float(histogram.iloc[-2]) if len(histogram) >= 2 and not pd.isna(histogram.iloc[-2]) else 0.0
            # ✅ v80.1 FIX: BPS formatı - PEPE, BONK gibi düşük fiyatlı coinler için
            if current_price > 0:
                macd_hist_1h_bps = (macd_hist_1h / current_price) * 10000
                macd_hist_1h_prev_bps = (macd_hist_1h_prev / current_price) * 10000
    except:
        pass
    
    # ✅ v45 NEW: RSI Divergence hesapla (1h timeframe - en güvenilir)
    # ✅ v91.1 NOTE: ENTER ve FLAG_EXIT için df_1h kullanılır (Backtest ile uyumlu)
    divergence_result = {"bearish": 0.0, "bullish": 0.0, "detail": ""}
    try:
        divergence_enabled = st.session_state.get("divergence_enabled", True)
        divergence_lookback = st.session_state.get("divergence_lookback", 20)
        
        if divergence_enabled and df_1h is not None and len(df_1h) >= divergence_lookback * 2 + 10:
            close_1h = df_1h["close"].astype(float)
            rsi_1h_series = _rsi(close_1h, rsi_len, method=rsi_method)
            divergence_result = detect_rsi_divergence_leading(close_1h, rsi_1h_series, lookback=divergence_lookback)
    except:
        pass
    
    # ✅ v45 NEW: Volume Spike hesapla (15m timeframe - en hızlı tepki)
    volume_spike_result = {"has_spike": False, "spike_ratio": 1.0, "direction": "NEUTRAL", "strength": 0.0, "detail": ""}
    try:
        volume_spike_enabled = st.session_state.get("volume_spike_enabled", True)
        volume_spike_threshold = st.session_state.get("volume_spike_threshold", 1.0)
        volume_spike_lookback = st.session_state.get("volume_spike_lookback", 20)
        
        if volume_spike_enabled and df_15m is not None and len(df_15m) >= volume_spike_lookback + 10:
            volume_spike_result = detect_volume_spike_leading(df_15m, lookback=volume_spike_lookback, spike_threshold=volume_spike_threshold)
    except:
        pass
    
    # ✅ v45 NEW: Short-Term Momentum hesapla (15m timeframe - en hızlı tepki)
    # ✅ v94 FIX: Entry ve FLAG_EXIT için AYNI 15m verisi kullanılır
    stm_result = {"momentum_pct": 0.0, "direction": "FLAT", "strength": 0.0, "detail": ""}
    try:
        stm_enabled = st.session_state.get("stm_enabled", True)
        stm_lookback = st.session_state.get("stm_lookback", 7)
        
        if stm_enabled and df_15m is not None and len(df_15m) >= stm_lookback + 5:
            stm_result = detect_short_term_momentum_leading(df_15m, lookback=stm_lookback)
    except:
        pass
    
    # ✅ v74 UPDATE: Candle Patterns hesapla (v1 veya v2)
    candle_result = {"pattern": "NONE", "direction": "NEUTRAL", "strength": 0.0, "tier": 0, "volume_confirmed": False, "detail": ""}
    candle_blocked = False
    try:
        candle_enabled = st.session_state.get("candle_enabled", True)
        candle_version = st.session_state.get("candle_version", 2)  # ✅ v74: Default v2
        
        if candle_enabled and df_1h is not None and len(df_1h) >= 5:
            if candle_version == 2:
                # ✅ v74: Gold Standard v2 kullan
                candle_min_tier = st.session_state.get("candle_min_tier", 3)
                candle_min_strength = st.session_state.get("candle_min_strength", 0.5)
                
                candle_blocked, candle_result = get_candle_block_v2(
                    df_1h, 
                    min_strength=candle_min_strength,
                    min_tier=candle_min_tier,
                    volume_mult=1.5,
                    require_volume=False
                )
            else:
                # v1: Eski yöntem
                candle_result = detect_candle_patterns_leading(df_1h)
                if candle_result.get("direction") == "BEARISH":
                    candle_blocked = True
    except:
        pass
    
    # Eksik veri kontrolü
    if p15m is None or p1h is None or p4h is None:
        # ✅ v53.48: Yetersiz veri logla (örnekleme ile - %10)
        if random.random() < 0.10:
            missing = []
            if p15m is None: missing.append("15m")
            if p1h is None: missing.append("1h")
            if p4h is None: missing.append("4h")
            _append_log_txt(f"⚠️ YETERSİZ VERİ: {symbol} | Eksik TF: {', '.join(missing)} | min_bars: {min_15m}/{min_1h}/{min_4h}")
        return {
            "score": 50,
            "action": "HOLD",
            "reason": "Yetersiz veri",
            "breakdown": {"TREND": 0, "MOM": 0, "BB": 0, "VOL": 0, "REG": 0, "RISK": 0},
            "raw_data": {},
            "p_up": 0.5,
            "thresholds": {"enter": enter_base, "exit": exit_base, "panic": panic, "hold_floor": hold_floor}
        }
    
    # ═══════════════════════════════════════════════════════════════════════
    # ALT SKORLAR (0..1)
    # ═══════════════════════════════════════════════════════════════════════
    
    # A) Trend
    trend_15m = 0.6 * p15m["trend_up"] + 0.4 * p15m["ema_spread"]
    trend_1h = 0.6 * p1h["trend_up"] + 0.4 * p1h["ema_spread"]
    trend_4h = 0.6 * p4h["trend_up"] + 0.4 * p4h["ema_spread"]
    TREND = w4h * trend_4h + w1h * trend_1h + w15m * trend_15m
    
    # B) Momentum (RSI)
    MOM = w4h * p4h["rsi_bull"] + w1h * p1h["rsi_bull"] + w15m * p15m["rsi_bull"]
    
    # C) Volatilite / Bollinger
    bb_15m = 0.7 * p15m["bb_strength"] + 0.3 * p15m["bb_walk"]
    bb_1h = 0.7 * p1h["bb_strength"] + 0.3 * p1h["bb_walk"]
    bb_4h = 0.7 * p4h["bb_strength"] + 0.3 * p4h["bb_walk"]
    BB = w4h * bb_4h + w1h * bb_1h + w15m * bb_15m
    
    # D) Hacim teyidi
    VOL = 0.6 * p15m["vol_boost"] + 0.4 * p1h["vol_boost"]
    
    # E) Rejim gücü (DMI/ADX)
    reg_15m = 0.7 * p15m["adx_strength"] + 0.3 * p15m["di_bias"]
    reg_1h = 0.7 * p1h["adx_strength"] + 0.3 * p1h["di_bias"]
    reg_4h = 0.7 * p4h["adx_strength"] + 0.3 * p4h["di_bias"]
    REG = w4h * reg_4h + w1h * reg_1h + w15m * reg_15m
    
    # F) Risk cezası (overheat + zayıflayan rejim)
    R_over = 0.5 * p15m["rsi_overheat"] + 0.3 * p1h["rsi_overheat"] + 0.2 * p4h["rsi_overheat"]
    R_reg = _clamp((50 - p4h["raw_rsi"]) / 10)
    RISK = 0.65 * R_over + 0.35 * R_reg
    
    # ═══════════════════════════════════════════════════════════════════════
    # FINAL SKOR (0-100)
    # ═══════════════════════════════════════════════════════════════════════
    score_raw = (
        0.28 * TREND +
        0.22 * MOM +
        0.15 * BB +
        0.12 * VOL +
        0.23 * REG -
        0.15 * RISK
    )
    
    SCORE = round(100 * _clamp(score_raw))
    
    # P_UP (Confluence uyumluluğu için) - Skor 0-100'ü 0-1'e dönüştür
    p_up = _clamp(SCORE / 100)
    
    # ═══════════════════════════════════════════════════════════════════════
    # DİNAMİK EŞİK (ADX'e göre) - v24 ile aynı
    # ═══════════════════════════════════════════════════════════════════════
    adx_4h = p4h["raw_adx"]
    rsi_4h = p4h["raw_rsi"]
    rsi_1h = p1h["raw_rsi"]
    rsi_15m = p15m["raw_rsi"]  # ✅ v29: RSI 15m eklendi
    
    if adx_4h > 35:
        enter_thr = enter_base - 2
        exit_thr = exit_base + 2
    elif adx_4h <= 25:
        enter_thr = enter_base + 2
        exit_thr = exit_base - 2
    else:
        enter_thr = enter_base
        exit_thr = exit_base
    
    # ═══════════════════════════════════════════════════════════════════════
    # ✅ v25 YENİ: MOMENTUM YÖN FİLTRESİ (Walk-Forward ile doğrulanmış)
    # ✅ v53.48: 15m+1h kombinasyonu (4h çok yavaş hareket ediyor)
    # ✅ v53.67: Eşik tabanlı mantık - momentum_aligned <= -0.5 ise BLOCK
    #           (Her iki TF de düşüyorsa veya biri düşüp diğeri sabit ise)
    # ✅ v27: UI'den kapatılabilir (momentum_filter_enabled)
    # ═══════════════════════════════════════════════════════════════════════
    momentum_dir_15m = p15m.get("rsi_direction", 0)
    momentum_dir_1h = p1h.get("rsi_direction", 0)
    momentum_dir_4h = p4h.get("rsi_direction", 0)  # Loglama için sakla
    momentum_aligned = (momentum_dir_15m + momentum_dir_1h) / 2  # -1 to +1 (15m+1h)
    
    # ✅ v53.48: Debug log (örnekleme ile - %5)
    if random.random() < 0.05:
        _append_log_txt(f"📊 MOM_DEBUG: {symbol} | Dir_15m={momentum_dir_15m:+.0f}, Dir_1h={momentum_dir_1h:+.0f}, Dir_4h={momentum_dir_4h:+.0f} | Aligned={momentum_aligned:+.1f}")
    
    # ✅ v27: UI'den momentum filter durumunu oku
    try:
        momentum_filter_enabled = st.session_state.get("momentum_filter_enabled", True)  # ✅ v75: AÇIK
    except:
        momentum_filter_enabled = True  # ✅ v75: AÇIK
    
    # ═══════════════════════════════════════════════════════════════════════
    # KARAR MANTİĞİ - v93 Backtest Uyumlu (Basitleştirilmiş)
    # ═══════════════════════════════════════════════════════════════════════
    # ✅ v93: RSI kontrolleri Score Engine'den ÇIKARILDI
    # Action sadece SCORE'a göre belirlenir (Backtest ile uyumlu)
    # RSI ve diğer filtreler ENTRY bloğunda ayrıca kontrol edilir
    # ═══════════════════════════════════════════════════════════════════════
    vol_boost_15m = p15m["vol_boost"]
    
    action = "HOLD"
    reason = ""
    
    # PANIC EXIT (score + volume)
    if SCORE <= panic and vol_boost_15m >= 0.6:
        action = "PANIC_EXIT"
        reason = f"PANIC: Score={SCORE}≤{panic}, VolBoost={vol_boost_15m:.2f}"
    
    # EXIT (sadece score'a göre - Backtest uyumlu)
    elif SCORE <= exit_thr:
        action = "EXIT"
        reason = f"EXIT: Score={SCORE}≤{exit_thr}"
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # ENTER - v94 FIX: Backtest ile uyumlu filtre mantığı (v92'den restore)
    # Tüm RSI koşulları + Tüm BLOCK filtreleri geçmeli
    # ═══════════════════════════════════════════════════════════════════════════════
    elif SCORE >= enter_thr and rsi_15m >= enter_rsi_15m_min and rsi_15m <= enter_rsi_15m_max and rsi_4h >= enter_rsi_4h_min and rsi_1h >= enter_rsi_1h_min:
        # ✅ Shadow Trading için fiyat bilgisi
        _shadow_price = df_15m["close"].iloc[-1] if df_15m is not None and len(df_15m) > 0 else 0
        
        # ══════════════════════════════════════════════════════════════════════
        # BLOCK 1: DIV_BLOCK - RSI Divergence filter (1h TF)
        # Bearish divergence varsa ENTER engelle
        # ══════════════════════════════════════════════════════════════════════
        div_block_enabled = st.session_state.get("div_block_enabled", True)
        div_threshold = st.session_state.get("divergence_threshold", 20) / 100
        
        if div_block_enabled and divergence_result.get("bearish", 0) >= div_threshold:
            action = "HOLD"
            reason = f"DIV_BLOCK: Score={SCORE}, Bearish Div={divergence_result['bearish']:.0%} ({divergence_result.get('detail', '')})"
            # Shadow trade kaydet
            if _is_shadow_trading_enabled() and _shadow_price > 0:
                try:
                    log_shadow_trade(symbol, _shadow_price, "DIV_BLOCK", reason, SCORE)
                except:
                    pass
        
        # ══════════════════════════════════════════════════════════════════════
        # BLOCK 2: VOL_BLOCK - Volume Spike filter (15m TF)
        # Satış baskısı varsa ENTER engelle
        # ══════════════════════════════════════════════════════════════════════
        elif volume_spike_result.get("has_spike") and volume_spike_result.get("direction") == "SELL_PRESSURE":
            action = "HOLD"
            reason = f"VOL_BLOCK: Score={SCORE}, {volume_spike_result.get('detail', '')}"
            # Shadow trade kaydet
            if _is_shadow_trading_enabled() and _shadow_price > 0:
                try:
                    log_shadow_trade(symbol, _shadow_price, "VOL_BLOCK", reason, SCORE)
                except:
                    pass
        
        # ══════════════════════════════════════════════════════════════════════
        # BLOCK 3: STM_BLOCK - Short-Term Momentum filter (15m TF)
        # Güçlü düşüş varsa ENTER engelle
        # ══════════════════════════════════════════════════════════════════════
        elif stm_result.get("direction") in ["DOWN", "STRONG_DOWN"] and stm_result.get("momentum_pct", 0) <= -st.session_state.get("stm_threshold", 1.0):
            action = "HOLD"
            reason = f"STM_BLOCK: Score={SCORE}, {stm_result.get('detail', '')}"
            # Shadow trade kaydet
            if _is_shadow_trading_enabled() and _shadow_price > 0:
                try:
                    log_shadow_trade(symbol, _shadow_price, "STM_BLOCK", reason, SCORE)
                except:
                    pass
        
        # ══════════════════════════════════════════════════════════════════════
        # BLOCK 4: CANDLE_BLOCK - Candle Pattern filter (1h TF)
        # Bearish pattern varsa ENTER engelle
        # ══════════════════════════════════════════════════════════════════════
        elif candle_blocked:
            action = "HOLD"
            candle_ver = st.session_state.get("candle_version", 2)
            if candle_ver == 2:
                reason = f"CANDLE_v2_BLOCK: Score={SCORE}, {candle_result.get('pattern', 'NONE')} (Tier{candle_result.get('tier', 0)}, Str={candle_result.get('strength', 0):.2f})"
            else:
                reason = f"CANDLE_BLOCK: Score={SCORE}, {candle_result.get('detail', '')}"
            # Shadow trade kaydet
            if _is_shadow_trading_enabled() and _shadow_price > 0:
                try:
                    log_shadow_trade(symbol, _shadow_price, "CANDLE_BLOCK", reason, SCORE)
                except:
                    pass
        
        # ══════════════════════════════════════════════════════════════════════
        # BLOCK 5: MOM_BLOCK - Momentum Yön filter (15m + 1h kombine)
        # ✅ v53.67: Eşik tabanlı mantık (momentum_aligned <= -0.5)
        # ══════════════════════════════════════════════════════════════════════
        elif momentum_filter_enabled and momentum_aligned <= -0.5:
            action = "HOLD"
            reason = f"MOM_BLOCK: Score={SCORE}, MomAligned={momentum_aligned:+.1f}≤-0.5, Dir_15m={momentum_dir_15m:+.0f}, Dir_1h={momentum_dir_1h:+.0f}"
            # Shadow trade kaydet
            if _is_shadow_trading_enabled() and _shadow_price > 0:
                try:
                    log_shadow_trade(symbol, _shadow_price, "MOM_BLOCK", reason, SCORE)
                except:
                    pass
        
        # ══════════════════════════════════════════════════════════════════════
        # TÜM BLOKLAR GEÇTİ → ENTER!
        # ══════════════════════════════════════════════════════════════════════
        else:
            action = "ENTER"
            reason = f"ENTER: Score={SCORE}≥{enter_thr}, RSI_15m={rsi_15m:.1f}∈[{enter_rsi_15m_min},{enter_rsi_15m_max}], RSI_1h={rsi_1h:.1f}≥{enter_rsi_1h_min}, RSI_4h={rsi_4h:.1f}≥{enter_rsi_4h_min}"
    
    # ✅ v53.52: RSI 15m aşırı alımda - ENTER engelle
    elif SCORE >= enter_thr and rsi_15m > enter_rsi_15m_max and rsi_4h >= enter_rsi_4h_min and rsi_1h >= enter_rsi_1h_min:
        action = "HOLD"
        reason = f"RSI_OVERBOUGHT_BLOCK: Score={SCORE}≥{enter_thr} UYGUN ama RSI_15m={rsi_15m:.1f}>{enter_rsi_15m_max} (Aşırı Alım)"
        _shadow_price = df_15m["close"].iloc[-1] if df_15m is not None and len(df_15m) > 0 else 0
        if _is_shadow_trading_enabled() and _shadow_price > 0:
            try:
                log_shadow_trade(symbol, _shadow_price, "RSI_OVERBOUGHT_BLOCK", reason, SCORE)
            except:
                pass
    
    # ✅ RSI koşulları sağlanmıyor - HOLD (RSI_BLOCK)
    elif SCORE >= enter_thr:
        action = "HOLD"
        rsi_fails = []
        if rsi_15m < enter_rsi_15m_min:
            rsi_fails.append(f"RSI15m={rsi_15m:.1f}<{enter_rsi_15m_min}")
        if rsi_1h < enter_rsi_1h_min:
            rsi_fails.append(f"RSI1h={rsi_1h:.1f}<{enter_rsi_1h_min}")
        if rsi_4h < enter_rsi_4h_min:
            rsi_fails.append(f"RSI4h={rsi_4h:.1f}<{enter_rsi_4h_min}")
        reason = f"RSI_BLOCK: Score={SCORE}≥{enter_thr} UYGUN ama {', '.join(rsi_fails)}"
        _shadow_price = df_15m["close"].iloc[-1] if df_15m is not None and len(df_15m) > 0 else 0
        if _is_shadow_trading_enabled() and _shadow_price > 0:
            try:
                log_shadow_trade(symbol, _shadow_price, "RSI_BLOCK", reason, SCORE)
            except:
                pass
    
    # HOLD (score ortada)
    else:
        action = "HOLD"
        reason = f"HOLD: {exit_thr}<Score({SCORE})<{enter_thr}"
    
    return {
        "score": SCORE,
        "action": action,
        "reason": reason,
        "p_up": p_up,
        "thresholds": {
            "enter": enter_thr,
            "exit": exit_thr,
            "panic": panic,
            "hold_floor": hold_floor,
        },
        "breakdown": {
            "TREND": round(TREND * 100, 2),
            "MOM": round(MOM * 100, 2),
            "BB": round(BB * 100, 2),
            "VOL": round(VOL * 100, 2),
            "REG": round(REG * 100, 2),
            "RISK": round(RISK * 100, 2),
        },
        # ✅ v25: Momentum metrikleri
        "v25_metrics": {
            "momentum_aligned": round(momentum_aligned, 2),
            "momentum_1h": momentum_dir_1h,
            "momentum_4h": momentum_dir_4h,
        },
        # ✅ v45 NEW: RSI Divergence metrikleri
        "v45_divergence": {
            "bearish": divergence_result.get("bearish", 0),
            "bullish": divergence_result.get("bullish", 0),
            "detail": divergence_result.get("detail", ""),
        },
        # ✅ v45 NEW: Volume Spike metrikleri
        "v45_volume_spike": {
            "has_spike": volume_spike_result.get("has_spike", False),
            "spike_ratio": volume_spike_result.get("spike_ratio", 1.0),
            "direction": volume_spike_result.get("direction", "NEUTRAL"),
            "strength": volume_spike_result.get("strength", 0),
            "detail": volume_spike_result.get("detail", ""),
        },
        # ✅ v45 NEW: Short-Term Momentum metrikleri
        "v45_stm": {
            "momentum_pct": stm_result.get("momentum_pct", 0),
            "direction": stm_result.get("direction", "FLAT"),
            "strength": stm_result.get("strength", 0),
            "detail": stm_result.get("detail", ""),
        },
        # ✅ v74 UPDATE: Candle Pattern metrikleri (v2 destekli)
        "v45_candle": {
            "pattern": candle_result.get("pattern", "NONE"),
            "direction": candle_result.get("direction", "NEUTRAL"),
            "strength": candle_result.get("strength", 0),
            "tier": candle_result.get("tier", 0),  # ✅ v74 YENİ
            "volume_confirmed": candle_result.get("volume_confirmed", False),  # ✅ v74 YENİ
            "blocked": candle_blocked,  # ✅ v74 YENİ
            "detail": candle_result.get("detail", ""),
        },
        # ✅ v40.2 NEW: Analiz için ek metrikler
        # ✅ v80.1 FIX: MACD BPS formatına güncellendi
        "analytics": {
            "macd_hist": round(macd_hist_1h, 10),  # ✅ v80.1: Daha fazla ondalık
            "macd_hist_bps": round(macd_hist_1h_bps, 4),  # ✅ v80.1: BPS formatı
            "macd_rising": 1 if macd_hist_1h_bps > 0 and macd_hist_1h_bps > macd_hist_1h_prev_bps else 0,  # ✅ v80.1: BPS bazlı kontrol
            "volume_ratio": round(VOL, 4),
            "bb_position": round(BB, 4),
            "ema_aligned": 1 if TREND > 0.5 else 0,
            "trend_score": round(TREND, 4),
            "reg_score": round(REG, 4),
        },
        "raw_data": {
            "15m": {
                "rsi": round(p15m["raw_rsi"], 2),
                "adx": round(p15m["raw_adx"], 2),
                "pdi": round(p15m["raw_pdi"], 2),
                "mdi": round(p15m["raw_mdi"], 2),
            },
            "1h": {
                "rsi": round(p1h["raw_rsi"], 2),
                "adx": round(p1h["raw_adx"], 2),
                "pdi": round(p1h["raw_pdi"], 2),
                "mdi": round(p1h["raw_mdi"], 2),
                "macd_hist": round(macd_hist_1h, 10),  # ✅ v80.1: Daha fazla ondalık
                "macd_hist_bps": round(macd_hist_1h_bps, 4),  # ✅ v80.1: BPS formatı
                "macd_hist_prev": round(macd_hist_1h_prev, 10),  # ✅ v80.1: Daha fazla ondalık
                "macd_hist_prev_bps": round(macd_hist_1h_prev_bps, 4),  # ✅ v80.1: BPS formatı
            },
            "4h": {
                "rsi": round(p4h["raw_rsi"], 2),
                "adx": round(p4h["raw_adx"], 2),
                "pdi": round(p4h["raw_pdi"], 2),
                "mdi": round(p4h["raw_mdi"], 2),
            },
        },
        # ✅ v53.51 DEBUG: RSI eşikleri ve momentum debug bilgisi
        "v53_debug": {
            "rsi_thresholds": {
                "enter_15m_min": enter_rsi_15m_min,
                "enter_1h_min": enter_rsi_1h_min,
                "enter_4h_min": enter_rsi_4h_min,
            },
            "rsi_values": {
                "rsi_15m": round(rsi_15m, 1),
                "rsi_1h": round(rsi_1h, 1),
                "rsi_4h": round(rsi_4h, 1),
            },
            "rsi_check": {
                "15m_ok": rsi_15m >= enter_rsi_15m_min,
                "1h_ok": rsi_1h >= enter_rsi_1h_min,
                "4h_ok": rsi_4h >= enter_rsi_4h_min,
            },
            "momentum": {
                "dir_15m": momentum_dir_15m,
                "dir_1h": momentum_dir_1h,
                "filter_enabled": momentum_filter_enabled,
            },
        }
    }


# ---------------- Sinyal Füzyonu ----------------
def _zigzag_last(df: pd.DataFrame):
    bi=df.index[df["Buy"]]; si=df.index[df["Sell"]]
    if len(bi)==0 and len(si)==0: return None,None
    last="BUY"; idx=bi[-1] if len(bi)>0 else None
    if len(si)>0 and (idx is None or si[-1]>idx): last="SELL"; idx=si[-1]
    return last, idx

def _ai_signal_at_index(df: pd.DataFrame, index: pd.Timestamp, sig: str) -> bool:
    """
    ZigZag sinyalinin AI tarafından onaylanıp onaylanmadığını kontrol eder.
    
    ✅ v10.40 FIX: Güvenli index erişimi ve debug loglama
    """
    try:
        if index not in df.index:
            _append_log_txt(f"⚠️ AI_ONAY: {sig} sinyali için index bulunamadı: {index}")
            return False
        
        if sig == "BUY":
            ai_buy_val = df.loc[index, "AI_Buy"]
            # ✅ v12 FIX: Debug log kaldırıldı (memory leak önleme)
            return bool(ai_buy_val)
        elif sig == "SELL":
            ai_sell_val = df.loc[index, "AI_Sell"]
            # ✅ v12 FIX: Debug log kaldırıldı (memory leak önleme)
            return bool(ai_sell_val)
        return False
    except Exception as e:
        _append_log_txt(f"⚠️ AI_ONAY HATA: {e}")
        return False

# ============================================================================
# ✅ v30 YENİ: CONFLUENCE SCORING SİSTEMİ
# ============================================================================
def calculate_confluence_score(
    signal: str,           # "BUY" veya "SELL"
    ai_p_up: float,        # AI olasılığı (0-1)
    df: pd.DataFrame,      # Fiyat verisi
    symbol: str,           # Sembol
    settings: dict = None  # Ayarlar
) -> dict:
    """
    Confluence Scoring Sistemi - Traffic Light Yaklaşımı
    
    VETO: MTF (geçmezse skor 0, işlem yok)
    SCORING: AI (40) + Regime (20) + SMC (20) + Sentiment (20) = 100 Puan
    
    Returns:
        dict: {"score": int, "reasons": list, "action": str, "size_mult": float}
    """
    settings = settings or {}
    score = 0
    reasons = []
    
    # ✅ v52 FIX: Interval'e göre DİNAMİK ağırlıklar
    # | Parametre   | 1m (Hiper) | 5m (Scalp) | 15m (Day) | 1h (Swing) | 4h (Position) |
    # |-------------|------------|------------|-----------|------------|---------------|
    # | AI          |     50     |     50     |    45     |     40     |      30       |
    # | SMC         |     30     |     25     |    25     |     20     |      20       |
    # | Regime      |     20     |     20     |    20     |     20     |      20       |
    # | Sentiment   |      0     |      5     |    10     |     20     |      30       |
    
    current_interval = settings.get("current_interval", "15m")
    
    # Interval'e göre ağırlık tablosu
    INTERVAL_WEIGHTS = {
        "1m":  {"ai": 50, "smc": 30, "regime": 20, "sentiment": 0},   # Hiper scalping
        "5m":  {"ai": 50, "smc": 25, "regime": 20, "sentiment": 5},   # Scalping
        "15m": {"ai": 45, "smc": 25, "regime": 20, "sentiment": 10},  # Day trading
        "1h":  {"ai": 40, "smc": 20, "regime": 20, "sentiment": 20},  # Swing
        "4h":  {"ai": 30, "smc": 20, "regime": 20, "sentiment": 30},  # Position
        "1d":  {"ai": 30, "smc": 20, "regime": 20, "sentiment": 30},  # Position (1d = 4h ile aynı)
    }
    
    # Mevcut interval için ağırlıkları al (yoksa 15m default)
    weights = INTERVAL_WEIGHTS.get(current_interval, INTERVAL_WEIGHTS["15m"])
    
    ai_weight = weights["ai"]
    regime_weight = weights["regime"]
    smc_weight = weights["smc"]
    sentiment_weight = weights["sentiment"]
    
    # ═══════════════════════════════════════════════════════════════════════
    # 1. HARD FILTER (VETO) - MTF Trend
    # ═══════════════════════════════════════════════════════════════════════
    if settings.get("mtf_filter", False):
        try:
            current_interval = settings.get("current_interval", "15m")
            # ✅ v52 FIX: ema_period'u settings'den al (kullanıcının seçtiği değer)
            mtf_ema_period = settings.get("mtf_ema_period", 200)
            mtf_ok, mtf_trend = check_mtf_filter(symbol, signal, current_interval, mtf_ema_period)
            
            if not mtf_ok:
                return {
                    "score": 0,
                    "reasons": [f"⛔ MTF VETO: {mtf_trend} trendi {signal} sinyaline karşı"],
                    "action": "VETO",
                    "size_mult": 0,
                    "breakdown": {"ai": 0, "regime": 0, "smc": 0, "sentiment": 0}
                }
            reasons.append(f"✅ MTF: {mtf_trend}")
        except Exception as e:
            reasons.append(f"⚠️ MTF: Hata ({e})")
    
    # ═══════════════════════════════════════════════════════════════════════
    # 2. SOFT FILTERS (PUANLAMA)
    # ═══════════════════════════════════════════════════════════════════════
    
    # A. AI Sinyali (+40 puan max)
    ai_score = 0
    if signal == "BUY":
        if ai_p_up >= 0.85:
            ai_score = ai_weight
            reasons.append(f"🤖 AI: Güçlü P_UP={ai_p_up:.2f} (+{ai_score})")
        elif ai_p_up >= 0.75:
            ai_score = int(ai_weight * 0.65)
            reasons.append(f"🤖 AI: Orta P_UP={ai_p_up:.2f} (+{ai_score})")
        elif ai_p_up >= 0.65:
            ai_score = int(ai_weight * 0.4)
            reasons.append(f"🤖 AI: Zayıf P_UP={ai_p_up:.2f} (+{ai_score})")
        else:
            reasons.append(f"🤖 AI: Yetersiz P_UP={ai_p_up:.2f} (+0)")
    else:  # SELL
        p_down = 1 - ai_p_up
        if p_down >= 0.85:
            ai_score = ai_weight
        elif p_down >= 0.75:
            ai_score = int(ai_weight * 0.65)
        elif p_down >= 0.65:
            ai_score = int(ai_weight * 0.4)
        reasons.append(f"🤖 AI: P_DOWN={p_down:.2f} (+{ai_score})")
    score += ai_score
    
    # B. Piyasa Rejimi (+20 puan max)
    # ✅ v52 FIX: regime_filter=True ise BEAR/RANGE rejiminde BUY için VETO
    regime_score = 0
    try:
        regime_filter_hard = settings.get("regime_filter", False)
        use_regime_scoring = settings.get("use_regime_scoring", True)
        low_adx_block = settings.get("low_adx_block", False)  # ✅ v32 YENİ
        adx_threshold = float(settings.get("adx_threshold", 25))  # ✅ v32 YENİ
        
        # ✅ v32 YENİ: Düşük ADX'te BUY Engelle (rejim ne olursa olsun)
        if low_adx_block and signal == "BUY":
            regime, adx_val = detect_market_regime(df, return_adx=True, adx_threshold=adx_threshold)
            if adx_val < adx_threshold:
                return {
                    "score": 0,
                    "reasons": [f"📉 LOW ADX VETO: ADX={adx_val:.1f} < {adx_threshold} (Trend zayıf, BUY engellendi)"],
                    "action": "VETO",
                    "size_mult": 0,
                    "breakdown": {"ai": 0, "regime": 0, "smc": 0, "sentiment": 0}
                }
        
        if regime_filter_hard or use_regime_scoring:
            regime = detect_market_regime(df)
            
            # ✅ v29 FIX: regime_filter=True → Sadece BEAR'da BUY engelle
            # BULL ve RANGE'de BUY sinyali üretilir, sadece BEAR'da engellenir
            if regime_filter_hard and signal == "BUY" and regime == "bear":
                return {
                    "score": 0,
                    "reasons": [f"🐻 REGIME VETO: BEAR rejiminde BUY engellendi"],
                    "action": "VETO",
                    "size_mult": 0,
                    "breakdown": {"ai": 0, "regime": 0, "smc": 0, "sentiment": 0}
                }
            
            # Puanlama (VETO geçtiyse)
            if signal == "BUY":
                if regime == "bull":
                    regime_score = regime_weight
                    reasons.append(f"🐂 Regime: BULL (+{regime_score})")
                elif regime == "range":
                    regime_score = int(regime_weight * 0.5)
                    reasons.append(f"📊 Regime: RANGE (+{regime_score})")
                else:  # bear
                    reasons.append("🐻 Regime: BEAR (+0)")
            else:  # SELL
                if regime == "bear":
                    regime_score = regime_weight
                elif regime == "range":
                    regime_score = int(regime_weight * 0.5)
                reasons.append(f"📊 Regime: {regime.upper()} (+{regime_score})")
        else:
            regime_score = int(regime_weight * 0.5)  # Kapalıysa nötr puan
    except:
        regime_score = int(regime_weight * 0.5)
    score += regime_score
    
    # C. SMC Onayı (+20 puan max)
    smc_score = 0
    try:
        if settings.get("smc_filter", False):
            smc_min = settings.get("smc_min_strength", 1)
            smc_data = get_smc_signal(df, min_strength=smc_min, symbol=symbol)  # ✅ v51 FIX: Cache için symbol eklendi
            smc_signal = smc_data.get("signal", "NEUTRAL")
            smc_strength = smc_data.get("strength", 0)
            
            if signal == "BUY" and smc_signal == "BUY":
                if smc_strength >= 2:
                    smc_score = smc_weight
                    reasons.append(f"🧠 SMC: Güçlü ({smc_data.get('reasons', ['OB'])[0]}) (+{smc_score})")
                else:
                    smc_score = int(smc_weight * 0.5)
                    reasons.append(f"🧠 SMC: Zayıf (+{smc_score})")
            elif signal == "SELL" and smc_signal == "SELL":
                smc_score = smc_weight if smc_strength >= 2 else int(smc_weight * 0.5)
                reasons.append(f"🧠 SMC: Supply (+{smc_score})")
            else:
                reasons.append("🧠 SMC: Onay yok (+0)")
        else:
            smc_score = int(smc_weight * 0.5)  # Kapalıysa nötr
    except:
        smc_score = int(smc_weight * 0.5)
    score += smc_score
    
    # D. Sentiment (+20 puan max)
    sentiment_score = 0
    try:
        if settings.get("sentiment_filter", False):
            sentiment_data = get_market_sentiment(symbol)
            sent_signal = sentiment_data.get("signal", "NEUTRAL")
            
            if signal == "BUY":
                if sent_signal == "STRONG_BUY":
                    sentiment_score = sentiment_weight
                    reasons.append(f"📈 Sentiment: Güçlü Alım (+{sentiment_score})")
                elif sent_signal == "BUY":
                    sentiment_score = int(sentiment_weight * 0.75)
                    reasons.append(f"📈 Sentiment: Alım (+{sentiment_score})")
                elif sent_signal == "NEUTRAL":
                    sentiment_score = int(sentiment_weight * 0.25)
                    reasons.append(f"📊 Sentiment: Nötr (+{sentiment_score})")
                else:
                    reasons.append("📉 Sentiment: Negatif (+0)")
            else:  # SELL
                if sent_signal in ["STRONG_SELL", "SELL"]:
                    sentiment_score = sentiment_weight
                elif sent_signal == "NEUTRAL":
                    sentiment_score = int(sentiment_weight * 0.25)
                reasons.append(f"📊 Sentiment: {sent_signal} (+{sentiment_score})")
        else:
            sentiment_score = int(sentiment_weight * 0.5)  # Kapalıysa nötr
    except:
        sentiment_score = int(sentiment_weight * 0.5)
    score += sentiment_score
    
    # ═══════════════════════════════════════════════════════════════════════
    # ✅ v52 YENİ: Confidence Çarpanları (Lite Metalabeling)
    # ═══════════════════════════════════════════════════════════════════════
    confidence_mult = 1.0
    confidence_reasons = []
    
    try:
        if df is not None and len(df) >= 20:
            close = df["close"].astype(float)
            high = df["high"].astype(float)
            low = df["low"].astype(float)
            volume = df["volume"].astype(float) if "volume" in df.columns else None
            
            # 1. Volatilite Kontrolü (ATR bazlı)
            # Optimal volatilite = daha güvenilir sinyal
            tr1 = high - low
            tr2 = abs(high - close.shift(1))
            tr3 = abs(low - close.shift(1))
            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            atr = tr.rolling(14).mean()
            
            atr_pct = (atr / close * 100).iloc[-1]
            avg_atr_pct = (atr / close * 100).rolling(50).mean().iloc[-1]
            
            if not pd.isna(atr_pct) and not pd.isna(avg_atr_pct) and avg_atr_pct > 0:
                vol_ratio = atr_pct / avg_atr_pct
                
                # Optimal volatilite aralığı: 0.7 - 1.5
                if 0.7 <= vol_ratio <= 1.5:
                    confidence_mult *= 1.1  # +10% bonus
                    confidence_reasons.append(f"✅ Vol:Optimal ({vol_ratio:.2f}x)")
                elif vol_ratio < 0.5:
                    confidence_mult *= 0.85  # -15% penalty (çok düşük vol = fake breakout riski)
                    confidence_reasons.append(f"⚠️ Vol:Düşük ({vol_ratio:.2f}x)")
                elif vol_ratio > 2.0:
                    confidence_mult *= 0.9  # -10% penalty (çok yüksek vol = belirsizlik)
                    confidence_reasons.append(f"⚠️ Vol:Yüksek ({vol_ratio:.2f}x)")
            
            # 2. Volume Spike Kontrolü
            # Yüksek volume = daha güvenilir sinyal
            if volume is not None:
                vol_ma = volume.rolling(20).mean()
                vol_ratio = (volume / vol_ma).iloc[-1]
                
                if not pd.isna(vol_ratio):
                    if vol_ratio >= 2.0:
                        confidence_mult *= 1.15  # +15% bonus (güçlü volume)
                        confidence_reasons.append(f"✅ Vol.Spike:{vol_ratio:.1f}x")
                    elif vol_ratio >= 1.5:
                        confidence_mult *= 1.05  # +5% bonus
                        confidence_reasons.append(f"✅ Vol.Up:{vol_ratio:.1f}x")
                    elif vol_ratio < 0.5:
                        confidence_mult *= 0.9  # -10% penalty (düşük volume = zayıf sinyal)
                        confidence_reasons.append(f"⚠️ Vol.Low:{vol_ratio:.1f}x")
            
            # 3. Trend Uyumu Kontrolü (EMA)
            if len(df) >= 21:
                ema8 = close.ewm(span=8, adjust=False).mean()
                ema21 = close.ewm(span=21, adjust=False).mean()
                
                ema8_val = ema8.iloc[-1]
                ema21_val = ema21.iloc[-1]
                
                if signal == "BUY" and ema8_val > ema21_val:
                    confidence_mult *= 1.05  # +5% bonus
                    confidence_reasons.append("✅ EMA:Uyumlu")
                elif signal == "SELL" and ema8_val < ema21_val:
                    confidence_mult *= 1.05  # +5% bonus
                    confidence_reasons.append("✅ EMA:Uyumlu")
                elif signal == "BUY" and ema8_val < ema21_val:
                    confidence_mult *= 0.95  # -5% penalty
                    confidence_reasons.append("⚠️ EMA:Ters")
                elif signal == "SELL" and ema8_val > ema21_val:
                    confidence_mult *= 0.95  # -5% penalty
                    confidence_reasons.append("⚠️ EMA:Ters")
        
        # Çarpan sınırları: 0.7 - 1.3
        confidence_mult = max(0.7, min(confidence_mult, 1.3))
        
    except Exception as e:
        confidence_mult = 1.0
        confidence_reasons = [f"⚠️ Conf.Err"]
    
    # Final skoru hesapla
    original_score = score
    score = int(score * confidence_mult)
    
    # Log için reason ekle
    if confidence_mult != 1.0:
        reasons.append(f"🎯 Conf: {confidence_mult:.2f}x ({original_score}→{score}) [{', '.join(confidence_reasons)}]")
    
    # ═══════════════════════════════════════════════════════════════════════
    # 3. KARAR VE POZİSYON BOYUTU
    # ═══════════════════════════════════════════════════════════════════════
    min_score = settings.get("min_buy_score", 70) if signal == "BUY" else settings.get("min_sell_score", 50)  # v52 GOLD: BUY 50→70
    
    # ✅ v95.4 FIX: Tüm hardcoded değerler artık UI'den ayarlanabilir
    entry_offset = settings.get("entry_offset", 10)  # ENTRY = min_score + offset
    entry_threshold = min_score + entry_offset
    strong_entry_threshold = settings.get("strong_entry_threshold", 90)  # STRONG_ENTRY eşiği
    
    # ✅ v95.4: Size multiplier'lar UI'den ayarlanabilir
    size_mult_strong = settings.get("size_mult_strong", 1.5)
    size_mult_entry = settings.get("size_mult_entry", 1.0)
    size_mult_weak = settings.get("size_mult_weak", 0.7)
    
    # ✅ v52 FIX: min_score altında kesinlikle işlem açılmaz
    if score < min_score:
        action = "HOLD"
        size_mult = 0
    elif score >= strong_entry_threshold:
        action = "STRONG_ENTRY"
        size_mult = size_mult_strong
    elif score >= entry_threshold:
        action = "ENTRY"
        size_mult = size_mult_entry
    else:  # min_score <= score < entry_threshold
        action = "WEAK_ENTRY"
        size_mult = size_mult_weak
    
    return {
        "score": score,
        "reasons": reasons,
        "action": action,
        "size_mult": size_mult,
        "breakdown": {
            "ai": ai_score,
            "regime": regime_score,
            "smc": smc_score,
            "sentiment": sentiment_score
        },
        # ✅ v52 YENİ: Confidence bilgileri UI için
        "confidence": {
            "multiplier": confidence_mult,
            "original_score": original_score,
            "reasons": confidence_reasons
        }
    }

def fused_signal(df: pd.DataFrame, use_ai_flag: bool, mode: str, 
                 calculated_buy_thr: float = None, calculated_sell_thr: float = None,
                 symbol: str = "", exchange: str = "binance"):
    """
    Sinyal belirleme fonksiyonu.
    
    Score Engine modda: MTF skor motorunu kullanır (EMA+BOLL+RSI+Hacim+DMI/ADX)
    AI-only modda: Sadece SON bar'ın p_up değerine bakılır
    ZigZag modda: ZigZag pivot noktaları kullanılır
    
    ✅ v53: Score Engine modu eklendi
    """
    candidate_sig = None
    candidate_idx = None

    # ═══════════════════════════════════════════════════════════════════════
    # SCORE ENGINE MODU
    # ═══════════════════════════════════════════════════════════════════════
    if mode == "Score Engine (MTF)":
        try:
            # UI'dan eşikleri oku
            enter_thr = st.session_state.get("score_enter", 60)
            exit_thr = st.session_state.get("score_exit", 60)
            hold_floor = st.session_state.get("score_hold", 55)
            panic_thr = st.session_state.get("score_panic", 25)
            
            # ✅ v16: Coin bazlı EXIT eşiği kontrolü
            if symbol:
                try:
                    bot_settings_for_exit = {
                        "smart_preset_enabled": st.session_state.get("smart_preset_enabled", True),
                        "coin_sltp_overrides": st.session_state.get("coin_sltp_overrides", {}),
                    }
                    sltp_config = get_sltp_for_symbol(symbol, bot_settings_for_exit)
                    coin_exit = sltp_config.get('exit')
                    if coin_exit is not None:
                        exit_thr = coin_exit
                        # Log sadece %1 örnekleme
                        if random.randint(1, 100) == 1:
                            _append_log_txt(f"🎯 COIN EXIT: {symbol} - EXIT eşiği {coin_exit} (kaynak: {sltp_config.get('source', 'unknown')})")
                except:
                    pass
            
            # TF ağırlıkları
            w_4h = st.session_state.get("score_w_4h", 0.50)
            w_1h = st.session_state.get("score_w_1h", 0.30)
            w_15m = st.session_state.get("score_w_15m", 0.20)
            
            # v29: ENTER/EXIT RSI koşulları (15m eklendi)
            # ✅ v53.52: enter_rsi_15m_max eklendi (aşırı alımda giriş engelle)
            enter_rsi_15m_min = st.session_state.get("enter_rsi_15m_min", 40)
            enter_rsi_15m_max = st.session_state.get("enter_rsi_15m_max", 85)  # ✅ v76.1: 75→85
            enter_rsi_1h_min = st.session_state.get("enter_rsi_1h_min", 65)
            enter_rsi_4h_min = st.session_state.get("enter_rsi_4h_min", 45)
            exit_rsi_15m_max = st.session_state.get("exit_rsi_15m_max", 75)
            exit_rsi_1h_max = st.session_state.get("exit_rsi_1h_max", 65)
            
            # Skor motoru çağır
            score_result = atlas_score_mtf(
                exchange=exchange,
                symbol=symbol,
                w15m=w_15m, w1h=w_1h, w4h=w_4h,
                enter_base=enter_thr, exit_base=exit_thr,
                panic=panic_thr, hold_floor=hold_floor,
                enter_rsi_15m_min=enter_rsi_15m_min,  # v29
                enter_rsi_15m_max=enter_rsi_15m_max,  # ✅ v53.52 YENİ
                enter_rsi_1h_min=enter_rsi_1h_min,
                enter_rsi_4h_min=enter_rsi_4h_min,
                exit_rsi_15m_max=exit_rsi_15m_max,    # v29
                exit_rsi_1h_max=exit_rsi_1h_max
            )
            
            action = score_result.get("action", "HOLD")
            score = score_result.get("score", 50)
            
            # Session state'e skor bilgilerini kaydet (UI gösterimi için)
            st.session_state[f"_score_result_{symbol}"] = score_result
            
            # ✅ v53: Global store'a da kaydet (LWM Re-entry için thread-safe erişim)
            try:
                with _global_settings_lock:
                    if "score_values" not in _GLOBAL_DATA_STORE:
                        _GLOBAL_DATA_STORE["score_values"] = {}
                    _GLOBAL_DATA_STORE["score_values"][symbol] = score
            except:
                pass
            
            # Son bar index'i
            last_idx = df.index[-1] if len(df) > 0 else None
            
            if action == "ENTER":
                candidate_sig = "BUY"
                candidate_idx = last_idx
                
                # ✅ v32 YENİ: Düşük ADX'te BUY Engelle (Score Engine için)
                # ✅ v53.46 FIX: Seçilen bar aralığındaki ADX kullan (UI ile tutarlı)
                try:
                    low_adx_block = st.session_state.get("low_adx_block", False)
                    adx_threshold = float(st.session_state.get("adx_threshold", 25))
                    
                    if low_adx_block:
                        # Seçilen bar aralığındaki ADX'i kontrol et (UI Rejim/ADX ile tutarlı)
                        _, current_adx = detect_market_regime(df, return_adx=True, adx_threshold=adx_threshold)
                        if current_adx < adx_threshold:
                            _append_log_txt(f"📉 LOW ADX BLOCK: {symbol} BUY engellendi (ADX={current_adx:.1f} < {adx_threshold})")
                            return None, last_idx
                except Exception as e:
                    pass
                
                # ✅ v36 YENİ: MACD Rising Filtresi (Score Engine için)
                # ✅ v80.1 FIX: BPS formatı - düşük fiyatlı coinler için (PEPE, BONK, FLOKI)
                # MACD Histogram > 0 VE önceki bardan yükseliyor olmalı
                try:
                    macd_rising_filter = st.session_state.get("macd_rising_filter", True)  # ✅ v76.1: default AÇIK
                    
                    if macd_rising_filter:
                        # 1h MACD histogram'ı kontrol et (BPS formatı)
                        raw_1h = score_result.get("raw_data", {}).get("1h", {})
                        macd_hist_bps = raw_1h.get("macd_hist_bps", 0)  # ✅ v80.1: BPS formatı
                        macd_hist_prev_bps = raw_1h.get("macd_hist_prev_bps", 0)
                        
                        # MACD Rising: Histogram BPS > 0 VE yükseliyor
                        macd_ok = (macd_hist_bps > 0) and (macd_hist_bps > macd_hist_prev_bps)
                        
                        if not macd_ok:
                            if random.random() < 0.05:  # %5 örnekleme
                                _append_log_txt(f"📊 MACD RISING BLOCK: {symbol} BUY engellendi (Hist={macd_hist_bps:.2f}bps, Prev={macd_hist_prev_bps:.2f}bps)")
                            return None, last_idx
                except Exception as e:
                    pass
                
                # ✅ v93 YENİ: RSI Filtresi (Backtest uyumlu - Entry'de kontrol)
                # FLAG_EXIT ile aynı RSI eşiklerini kullan
                try:
                    # RSI değerlerini al
                    raw_data = score_result.get("raw_data", {})
                    rsi_15m = raw_data.get("15m", {}).get("rsi", 50)
                    rsi_1h = raw_data.get("1h", {}).get("rsi", 50)
                    rsi_4h = raw_data.get("4h", {}).get("rsi", 50)
                    
                    # RSI eşiklerini al (UI ayarları)
                    rsi_15m_min = st.session_state.get("enter_rsi_15m_min", 35)
                    rsi_15m_max = st.session_state.get("enter_rsi_15m_max", 95)
                    rsi_1h_min = st.session_state.get("enter_rsi_1h_min", 65)
                    rsi_4h_min = st.session_state.get("enter_rsi_4h_min", 35)
                    
                    # RSI kontrolleri
                    rsi_fails = []
                    if rsi_15m < rsi_15m_min:
                        rsi_fails.append(f"RSI15m={rsi_15m:.1f}<{rsi_15m_min}")
                    if rsi_15m > rsi_15m_max:
                        rsi_fails.append(f"RSI15m={rsi_15m:.1f}>{rsi_15m_max}")
                    if rsi_1h < rsi_1h_min:
                        rsi_fails.append(f"RSI1h={rsi_1h:.1f}<{rsi_1h_min}")
                    if rsi_4h < rsi_4h_min:
                        rsi_fails.append(f"RSI4h={rsi_4h:.1f}<{rsi_4h_min}")
                    
                    if rsi_fails:
                        if random.random() < 0.10:  # %10 örnekleme
                            _append_log_txt(f"📊 RSI_ENTRY_BLOCK: {symbol} BUY engellendi ({', '.join(rsi_fails)})")
                        return None, last_idx
                except Exception as e:
                    pass
                
                # ✅ v93 YENİ: DIV_BLOCK Filtresi (Backtest uyumlu - Entry'de kontrol)
                try:
                    div_block_enabled = st.session_state.get("div_block_enabled", True)
                    div_threshold = st.session_state.get("divergence_threshold", 20) / 100
                    
                    if div_block_enabled:
                        v45_div = score_result.get("v45_divergence", {})
                        bearish_div = v45_div.get("bearish", 0)
                        
                        if bearish_div >= div_threshold:
                            if random.random() < 0.10:  # %10 örnekleme
                                _append_log_txt(f"📊 DIV_ENTRY_BLOCK: {symbol} BUY engellendi (Bearish Div={bearish_div:.0%})")
                            return None, last_idx
                except Exception as e:
                    pass
                
                # ✅ v93 YENİ: STM_BLOCK Filtresi (Backtest uyumlu - Entry'de kontrol)
                try:
                    stm_block_enabled = st.session_state.get("stm_block_enabled", True)
                    stm_threshold = st.session_state.get("stm_threshold", -1.0)
                    
                    if stm_block_enabled:
                        v45_stm = score_result.get("v45_stm", {})
                        stm_direction = v45_stm.get("direction", "FLAT")
                        stm_momentum = v45_stm.get("momentum_pct", 0)
                        
                        if stm_direction in ["DOWN", "STRONG_DOWN"] and stm_momentum <= stm_threshold:
                            if random.random() < 0.10:  # %10 örnekleme
                                _append_log_txt(f"📊 STM_ENTRY_BLOCK: {symbol} BUY engellendi ({stm_direction}, Mom={stm_momentum:.1f}%)")
                            return None, last_idx
                except Exception as e:
                    pass
                
            elif action in ["EXIT", "PANIC_EXIT"]:
                candidate_sig = "SELL"
                candidate_idx = last_idx
            else:
                # HOLD veya WEAK_HOLD - sinyal yok
                return None, last_idx
                
        except Exception as e:
            if random.random() < 0.01:
                _append_log_txt(f"⚠️ Score Engine hatası: {e}")
            return None, None
    
    # ═══════════════════════════════════════════════════════════════════════
    # ESKİ MODLAR (AI-only, ZigZag)
    # ═══════════════════════════════════════════════════════════════════════
    elif not use_ai_flag:
        candidate_sig, candidate_idx = _zigzag_last(df)
    elif mode == "AI-only" or mode == "AI-only (XGBoost)":
        # ✅ v10.18 FIX: AI-only modda SADECE son bar'ın p_up değerine bak
        # Geçmişteki bar'ları arama - bu tutarsızlık ve kafa karışıklığı yaratıyor
        if "AI_P_UP" not in df.columns or len(df) == 0:
            return None, None
        
        # Son bar'ın p_up değerini ve index'ini al
        last_idx = df.index[-1]
        current_p_up = df["AI_P_UP"].iloc[-1]
        
        # ✅ v10.37 FIX: Hesaplanan eşikleri kullan (Otomatik mod uyumluluğu)
        # Eğer calculated_*_thr geçirildiyse onları kullan, yoksa session_state'den oku
        if calculated_buy_thr is not None and calculated_sell_thr is not None:
            ai_buy_thr = float(calculated_buy_thr)
            ai_sell_thr = float(calculated_sell_thr)
        else:
            try:
                ai_buy_thr = float(st.session_state.get("ai_buy_thr", 0.80))
                ai_sell_thr = float(st.session_state.get("ai_sell_thr", 0.70))
            except:
                ai_buy_thr, ai_sell_thr = 0.80, 0.70
        
        # ŞU ANKİ p_up değerine göre sinyal belirle
        if current_p_up >= ai_buy_thr:
            candidate_sig = "BUY"
            candidate_idx = last_idx
        elif current_p_up <= ai_sell_thr:
            candidate_sig = "SELL"
            candidate_idx = last_idx
        else:
            # Nötr bölge - sinyal yok ama son bar'ın index'ini döndür
            return None, last_idx
    else:
        # ZigZag + AI onay modu
        z_sig, z_idx = _zigzag_last(df)
        if z_sig is not None and z_idx is not None:
            # ✅ v12: Sembol adı ile kontrol (log spam önleme - sadece işlem açılınca loglanır)
            p_up_at_idx = df.loc[z_idx, "AI_P_UP"] if "AI_P_UP" in df.columns and z_idx in df.index else 0.5
            ai_confirms = _ai_signal_at_index(df, z_idx, z_sig)
            if ai_confirms:
                # Log kaldırıldı - işlem açılırsa auto_trade'de loglanacak
                candidate_sig = z_sig
                candidate_idx = z_idx

    # 2. Adım: DİNAMİK BAR TAZELİK KONTROLÜ
    if candidate_sig is not None and candidate_idx is not None:
        try:
            # Sinyal zamanını ayarla (Timezone uyumlu hale getir)
            signal_time = candidate_idx
            if signal_time.tzinfo is None:
                signal_time = signal_time.tz_localize("UTC").tz_convert(TR)
            else:
                signal_time = signal_time.tz_convert(TR)
            
            current_time = pd.Timestamp.now(tz=TR)
            
            # Seçili bar aralığını (interval) sistemden öğren
            interval_map = {"1dk":"1m","5dk":"5m","15dk":"15m","1s":"1h","4s":"4h","1g":"1d"}
            selected_ui_interval = st.session_state.get('interval_select', "15dk")
            current_interval_code = interval_map.get(selected_ui_interval, "15m")
            
            # Bir barın saniye cinsinden süresini bul
            bar_seconds = get_interval_seconds(current_interval_code)
            
            # --- GÜNCELLENEN KISIM BAŞLANGICI ---
            # KURAL: Zaman dilimine göre dinamik bar toleransı
            if current_interval_code == "1m":
                MAX_BARS_AGE = 15  # 1 dk grafikte 15 bar (15 dk) geriye bak
            elif current_interval_code == "5m":
                MAX_BARS_AGE = 6   # 5 dk grafikte 6 bar (30 dk) geriye bak
            else:
                MAX_BARS_AGE = 3   # Diğerlerinde 3 bar
            # --- GÜNCELLENEN KISIM SONU ---
            
            max_age_seconds = bar_seconds * MAX_BARS_AGE
            
            # Sinyal yaşını hesapla
            age_seconds = (current_time - signal_time).total_seconds()
            
            # Eğer sinyal izin verilen süreden eskiyse GEÇERSİZ say
            if age_seconds > max_age_seconds:
                # ✅ v12: Sessizce reddet (log spam önleme)
                return None, None
                
        except Exception as e:
            # Hata durumunda (örneğin timezone hatası) sinyali geçirmeyip güvenli kalalım
            _append_log_txt(f"Sinyal zaman kontrolü hatası: {e}")
            pass

        return candidate_sig, candidate_idx

    return None, None

# ---------------- Trading Logic (v5.0 - Dual Write) ----------------
def get_trade_notional(symbol: str) -> Decimal:
    # --- YENİ: Ayarları global store'dan güvenli oku ---
    with _global_settings_lock:
        bot_settings = _GLOBAL_DATA_STORE.get("settings", {})
        trade_amount_type = bot_settings.get("trade_amount_type", "Sabit Miktar")
        trade_amount_fixed = bot_settings.get("trade_amount_fixed", 50.0)
        api_key = bot_settings.get("api_key_input")
        secret = bot_settings.get("secret_input")
        exchange = bot_settings.get("exchange")
        dry_run_state = bot_settings.get("dry_run", True)
        trade_amount_pct = bot_settings.get("trade_amount_pct", 10.0)
        
        # ✅ v12.1: Volatilite-bazlı position sizing ayarları
        vol_sizing_enabled = bot_settings.get("vol_sizing_enabled", False)
        smart_sizing_enabled = bot_settings.get("smart_sizing_enabled", False)  # ✅ v17
        base_risk_pct = bot_settings.get("base_risk_pct", 2.0)
        
        # ✅ v31 YENİ: Confluence size multiplier al
        confluence_mult = _GLOBAL_DATA_STORE.get("confluence_mult", {}).get(symbol, 1.0)
    # --- Değişiklik sonu ---

    # ✅ v17: Smart Position Sizing (Score + Regime + DD + Vol)
    if smart_sizing_enabled:
        try:
            quote = quote_asset_of(symbol)
            quote_free = get_balance(exchange, api_key, secret, quote)
            
            if quote_free is None or quote_free <= 0:
                if dry_run_state:
                    quote_free = D("1000")
                else:
                    _append_log_txt(f"⚠️ Smart Sizing: {quote} bakiye alınamadı, sabit miktar kullanılıyor")
                    return D(str(trade_amount_fixed))
            
            # Score ve regime bilgilerini al
            score_result = st.session_state.get(f"_score_result_{symbol}", {})
            score = score_result.get("score", 50)
            
            # Regime al
            try:
                df_live = _GLOBAL_DATA_STORE.get("dynamic_sltp", {}).get(symbol, {}).get("df_live")
                regime = detect_market_regime(df_live) if df_live is not None and len(df_live) > 50 else "bull"
            except:
                regime = "bull"
            
            # Consecutive losses
            consec_losses = get_consecutive_losses(symbol)
            
            # SL değerini al
            dynamic_sltp_data = _GLOBAL_DATA_STORE.get("dynamic_sltp", {}).get(symbol, {})
            if dynamic_sltp_data and time.time() - dynamic_sltp_data.get("timestamp", 0) < 300:
                sl_pct = dynamic_sltp_data.get("sl_pct", 0.03)
                df_live = dynamic_sltp_data.get("df_live")
            else:
                sl_pct = bot_settings.get("sl_pct", 0.03)
                df_live = None
            
            # Smart Position Sizing
            smart_result = calculate_smart_position_size(
                balance=float(quote_free),
                sl_pct=sl_pct,
                score=score,
                regime=regime,
                consecutive_losses=consec_losses,
                df=df_live,
                base_risk_pct=base_risk_pct
            )
            
            final_position = smart_result['position_size'] * confluence_mult
            _append_log_txt(f"🎯 Smart Sizing: {symbol} - Score={score}, Regime={regime}, Loss={consec_losses}, Mult={smart_result['final_multiplier']:.2f}x ({smart_result['reasoning']}) → ${final_position:.0f}")
            return D(str(final_position))
        except Exception as e:
            _append_log_txt(f"⚠️ Smart Sizing hatası ({symbol}): {e}, sabit miktar kullanılıyor")
            return D(str(trade_amount_fixed))

    # ✅ v12.1: Volatilite-bazlı Position Sizing
    if vol_sizing_enabled:
        try:
            # Bakiye al
            quote = quote_asset_of(symbol)
            quote_free = get_balance(exchange, api_key, secret, quote)
            
            if quote_free is None or quote_free <= 0:
                if dry_run_state:
                    quote_free = D("1000")  # Dry run için varsayılan bakiye
                else:
                    _append_log_txt(f"⚠️ Vol Sizing: {quote} bakiye alınamadı, sabit miktar kullanılıyor")
                    return D(str(trade_amount_fixed))
            
            # Dinamik SL değerini al (varsa)
            dynamic_sltp_data = _GLOBAL_DATA_STORE.get("dynamic_sltp", {}).get(symbol, {})
            if dynamic_sltp_data and time.time() - dynamic_sltp_data.get("timestamp", 0) < 300:
                sl_pct = dynamic_sltp_data.get("sl_pct", 0.03)
                df_live = dynamic_sltp_data.get("df_live")
                
                # Volatilite-bazlı pozisyon hesapla
                vol_position = calculate_volatility_position_size(
                    balance=float(quote_free),
                    base_risk_pct=base_risk_pct,
                    sl_pct=sl_pct,
                    df=df_live
                )
                # ✅ v31: Confluence multiplier uygula
                final_position = vol_position * confluence_mult
                # ✅ v17: Örneklemeli log - her 20 çağrıdan 1'i
                _sampled_log(f"📉 Vol Sizing: {symbol} - Bakiye={quote_free:.0f}, Risk=%{base_risk_pct}, SL=%{sl_pct:.1f}, Conf={confluence_mult}x → Pozisyon={final_position:.0f}", 20, "vol_sizing")
                return D(str(final_position))
            else:
                # Dinamik SL yoksa sabit SL ile hesapla
                sl_pct = bot_settings.get("sl_pct", 0.03)
                vol_position = calculate_volatility_position_size(
                    balance=float(quote_free),
                    base_risk_pct=base_risk_pct,
                    sl_pct=sl_pct,
                    df=None
                )
                # ✅ v31: Confluence multiplier uygula
                final_position = vol_position * confluence_mult
                # ✅ v17: Örneklemeli log - her 20 çağrıdan 1'i
                _sampled_log(f"📉 Vol Sizing: {symbol} - Bakiye={quote_free:.0f}, Risk=%{base_risk_pct}, SL=%{sl_pct}, Conf={confluence_mult}x → Pozisyon={final_position:.0f}", 20, "vol_sizing")
                return D(str(final_position))
        except Exception as e:
            _append_log_txt(f"⚠️ Vol Sizing hatası ({symbol}): {e}, sabit miktar kullanılıyor")
            return D(str(trade_amount_fixed))

    if trade_amount_type == "Sabit Miktar":
        # ✅ v31: Sabit miktarda da confluence multiplier uygula
        final_amount = float(trade_amount_fixed) * confluence_mult
        if confluence_mult != 1.0:
            # ✅ v17: Örneklemeli log - her 20 çağrıdan 1'i
            _sampled_log(f"📊 Trade Amount: {symbol} - Sabit={trade_amount_fixed}, Conf={confluence_mult}x → Final={final_amount:.0f}", 20, "trade_amount")
        return D(str(final_amount))
    
    quote = quote_asset_of(symbol); 
    quote_free = get_balance(exchange, api_key, secret, quote)
    
    if quote_free is None or quote_free <= 0:
        if dry_run_state: return D("50")
        _append_log_txt(f"UYARI: {quote} bakiye alınamadı/yok. Minimum 10 Notional kullanılıyor (SKIP beklenir).")
        return D("10")
    
    # ✅ v31: Yüzde bazlı hesaplamada da confluence multiplier uygula
    base_amount = quote_free * D(str(trade_amount_pct)) / D("100")
    final_amount = base_amount * D(str(confluence_mult))
    if confluence_mult != 1.0:
        # ✅ v17: Örneklemeli log - her 20 çağrıdan 1'i
        _sampled_log(f"📊 Trade Amount: {symbol} - Base={base_amount:.0f}, Conf={confluence_mult}x → Final={final_amount:.0f}", 20, "trade_amount")
    return final_amount
def manual_market_order_for(symbol: str, side: str) -> str:
    # ✅ DÜZELTME 3: Ayarları _GLOBAL_DATA_STORE'dan oku (st.session_state yerine)
    with _global_settings_lock:
        bot_settings = _GLOBAL_DATA_STORE.get("settings", {})
        
    api_key = bot_settings.get("api_key_input")
    secret = bot_settings.get("secret_input")
    exchange = bot_settings.get("exchange")
    
    if not api_key or not secret:
        return "API Anahtarları eksik (Global Store)."
    
    if side == "BUY":
        quote_or_notional = D("50")
    else:  # SELL
        # ✅ Pozisyondan quantity al, yoksa 0 (tümünü sat)
        with _global_positions_lock:
            pos = _GLOBAL_DATA_STORE["positions"].get(symbol)
        quote_or_notional = pos.get('qty', D("0")) if pos else D("0")
    
    client_order_id = _generate_client_order_id(symbol)
    
    note, log_row = place_market_order_and_wait(
        exchange, api_key, secret, symbol, side,
        quote_or_notional=quote_or_notional,
        slip_block_thr=D("0.02"), force_live=True,
        client_order_id=client_order_id
    )
    
    # ... (geri kalan kod aynı)

    if side == "SELL" and log_row and log_row["ok"] == "🟢":
        # ✅ CRITICAL FIX: DB-FIRST, RAM-LAST ordering (prevent data loss on crash)
        try:
            db_close_position(symbol)  # Step 1: DB first (persistent)
            _append_log_txt(f"✅ DB SYNC: {symbol} marked CLOSED (manual)")
            
            # Step 2: RAM last (temporary)
            with _global_positions_lock:
                if symbol in _GLOBAL_DATA_STORE["positions"]:
                    _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                    _append_log_txt(f"✅ RAM CLEANUP: {symbol} removed (manual)")
        except Exception as e:
            _append_log_txt(f"❌ ERROR during manual close: {symbol} - {e}")
    
    elif side == "SELL":
        is_insufficient_balance = note and ("bakiye yetersiz" in note.lower() or "insufficient" in note.lower() or "elde: 0" in note.lower())
        # YENİ EKLENEN KONTROL
        is_min_notional_fail = note and ("min notional şartı" in note.lower() and "sell atlandı" in note.lower())
        
        if is_insufficient_balance or is_min_notional_fail:
            log_reason = "Bakiye Yetersiz" if is_insufficient_balance else "Min Notional Hatası"
            _append_log_txt(f"POZİSYON (MANUEL SENKRONİZASYON): {symbol} manuel 'SELL' başarısız ({log_reason}). DB'den temizleniyor.")
            
            # ✅ CRITICAL FIX: DB-FIRST, RAM-LAST ordering
            try:
                db_close_position(symbol)  # Step 1: DB first (persistent)
                _append_log_txt(f"✅ DB SYNC: {symbol} marked CLOSED (manual error)")
                
                # Step 2: RAM last (temporary)
                with _global_positions_lock:
                    _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                _append_log_txt(f"✅ RAM CLEANUP: {symbol} removed (manual error)")
            except Exception as e:
                _append_log_txt(f"❌ ERROR during manual sync: {symbol} - {e}")
            
            return "OK (Senkronize edildi)"

    if log_row and log_row["ok"] == "🟢": return "OK"
    return note if note else "İşlem başarısız (Logları kontrol edin)."

def auto_trade(symbol: str, signal: str, ref_px: Decimal):
    # --- YENİ: Ayarları global store'dan güvenli oku ---
    with _global_settings_lock: 
        bot_settings = _GLOBAL_DATA_STORE.get("settings", {})
        api_key = bot_settings.get("api_key_input")
        secret = bot_settings.get("secret_input")
        exchange = bot_settings.get("exchange")
        dry_run_state = bot_settings.get("dry_run", True)
        slip_block_thr_pct = bot_settings.get("slip_block_thr_pct", 0.5)
        
        # ✅ v76.1 YENİ: Dinamik Kayma Eşiği parametreleri
        dynamic_slip_enabled = bot_settings.get("dynamic_slip_enabled", True)  # Default: AÇIK
        dynamic_slip_base = bot_settings.get("dynamic_slip_base", 0.05)  # Temel eşik %0.05
        dynamic_slip_delay = bot_settings.get("dynamic_slip_delay", 5.0)  # Retry arası bekleme
        
        enable_sl_tp = bot_settings.get("enable_sl_tp", False)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # ✅ v8 YENİ: Akıllı Preset ile SL/TP Belirleme
        # Öncelik: 1) Manuel Override 2) Akıllı Preset 3) Global Ayar
        # ═══════════════════════════════════════════════════════════════════════════════
        sltp_config = get_sltp_for_symbol(symbol, bot_settings)
        sltp_mode = sltp_config['mode']  # 'ATR' veya 'FIXED'
        sltp_sl = sltp_config['sl']
        sltp_tp = sltp_config['tp']
        sltp_source = sltp_config.get('source', 'unknown')
        
        # Default değerler (override/preset yoksa kullanılır)
        stop_loss_pct = bot_settings.get("sl_pct", 0.03)
        take_profit_pct = bot_settings.get("tp_pct", 3.0)
        sl_tp_mode = bot_settings.get("sl_tp_mode_radio", "Sabit SL/TP")
        
        # ✅ v8: Preset/Override FIXED ise direkt kullan
        if sltp_mode == 'FIXED' and sltp_source in ['preset', 'manual_override']:
            stop_loss_pct = sltp_sl
            take_profit_pct = sltp_tp
            if random.randint(1, 50) == 1:
                _append_log_txt(f"🎯 PRESET SL/TP: {symbol} - Sabit SL={stop_loss_pct}%, TP={take_profit_pct}% (kaynak: {sltp_source})")
        
        # ✅ v8 DEBUG: SL/TP modunu logla (her 100 işlemde 1)
        if random.randint(1, 100) == 1:
            _append_log_txt(f"🔧 SL/TP DEBUG: {symbol} - Mod={sl_tp_mode}, SL={stop_loss_pct}%, TP={take_profit_pct}%, Kaynak={sltp_source}")
        
        # ✅ v12.1 YENİ: Gelişmiş SL/TP ayarları
        atr_sl_enabled = bot_settings.get("atr_sl_enabled", False)
        atr_sl_mult = bot_settings.get("atr_sl_mult", 3.5)  # v52 GOLD: 2.0 → 3.5 (5m scalping için geniş stop)
        atr_tp_mult = bot_settings.get("atr_tp_mult", 3.0)  # ✅ v12.1 FIX: Eksik bağlantı
        
        # ✅ v8: Preset/Override ATR ise, preset çarpanlarını kullan
        if sltp_mode == 'ATR' and sltp_source in ['preset', 'manual_override']:
            atr_sl_enabled = True  # ATR modunu zorla aç
            atr_sl_mult = sltp_sl
            atr_tp_mult = sltp_tp
            if random.randint(1, 50) == 1:
                _append_log_txt(f"🎯 PRESET SL/TP: {symbol} - ATR {atr_sl_mult}×/{atr_tp_mult}× (kaynak: {sltp_source})")
        
        partial_tp_enabled = bot_settings.get("partial_tp_enabled", False)
        partial_tp1_mult = bot_settings.get("partial_tp1_mult", 1.5)
        partial_tp2_mult = bot_settings.get("partial_tp2_mult", 3.0)
        vol_sizing_enabled = bot_settings.get("vol_sizing_enabled", False)
        base_risk_pct = bot_settings.get("base_risk_pct", 2.0)
        
        # ✅ v52 FIX: Dinamik SL/TP - Cache yoksa veya eskiyse yerinde hesapla
        # ✅ v16 FIX: Preset FIXED ise ATR hesaplaması atla (cache üzerine yazmasın)
        skip_atr_for_fixed = (sltp_mode == 'FIXED' and sltp_source in ['preset', 'manual_override'])
        dynamic_sltp_data = _GLOBAL_DATA_STORE.get("dynamic_sltp", {}).get(symbol, {})
        if atr_sl_enabled and not skip_atr_for_fixed:
            use_cached = False
            # Cache var ve taze mi?
            if dynamic_sltp_data and time.time() - dynamic_sltp_data.get("timestamp", 0) < 300:
                stop_loss_pct = dynamic_sltp_data.get("sl_pct", stop_loss_pct)
                take_profit_pct = dynamic_sltp_data.get("tp_pct", take_profit_pct)
                use_cached = True
                # ✅ v17: Örneklemeli log - her 50 çağrıdan 1'i
                _sampled_log(f"📊 ATR SL/TP (cache): {symbol} - SL={stop_loss_pct:.1f}%, TP={take_profit_pct:.1f}%", 50, "atr_cache")
            else:
                # ✅ v52 FIX: Cache yoksa veya eskiyse, yerinde hesapla
                # df_live'ı almamız lazım - KLINE cache'ten
                try:
                    with _KLINE_CACHE_LOCK:
                        cached_df = _KLINE_CACHE["data"].get(symbol)
                    
                    if cached_df is not None and len(cached_df) >= 30:
                        dynamic_sl, dynamic_tp = calculate_dynamic_sl_tp(cached_df, atr_sl_mult, atr_tp_mult)
                        if dynamic_sl > 0:
                            stop_loss_pct = dynamic_sl
                            take_profit_pct = dynamic_tp
                            # ✅ v17: Örneklemeli log - her 20 çağrıdan 1'i
                            _sampled_log(f"📊 ATR SL/TP (hesaplandı): {symbol} - SL={stop_loss_pct:.1f}%, TP={take_profit_pct:.1f}%", 20, "atr_calc")
                        else:
                            _sampled_log(f"⚠️ ATR SL/TP: {symbol} hesaplanamadı, sabit değerler kullanılıyor", 20, "atr_warn")
                    else:
                        _sampled_log(f"⚠️ ATR SL/TP: {symbol} için KLINE verisi yok, sabit değerler kullanılıyor", 20, "atr_warn")
                except Exception as e:
                    if random.randint(1, 100) == 1:
                        _append_log_txt(f"⚠️ ATR SL/TP yerinde hesaplama hatası ({symbol}): {e}")
    # --- Değişiklik sonu ---

    slip_thr = D(str(slip_block_thr_pct)) / D("100")
    
    client_order_id = _generate_client_order_id(symbol)

    with _global_positions_lock:
        current_position = _GLOBAL_DATA_STORE["positions"].get(symbol)

    if signal == "BUY":
        # ✅ v17: Kill-Switch kontrolü
        try:
            ks_mgr = get_kill_switch_manager()
            ks_result = ks_mgr.check_can_trade(symbol)
            if not ks_result.get("can_trade", True):
                _append_log_txt(f"🛡️ KILL-SWITCH ENGEL: {symbol} BUY - {ks_result.get('reason', 'Trading durduruldu')}")
                return
        except Exception as e:
            if random.randint(1, 100) == 1:
                _append_log_txt(f"⚠️ Kill-switch kontrol hatası: {e}")
        
        # ✅ v8 YENİ: LWM takibindeki semboller için AI BUY engelle
        if HAS_LWM_REENTRY:
            try:
                lwm_mgr = get_lwm_manager()
                # ✅ v69 DEBUG: Her BUY sinyalinde LWM durumunu logla
                tracking_dict = lwm_mgr.get_all_tracking()
                tracking_keys = list(tracking_dict.keys())
                is_enabled = lwm_mgr.is_enabled()
                in_tracking = symbol in tracking_dict
                
                # v70: Sadece engelleme durumunda logla (spam önleme)
                if is_enabled and in_tracking:
                    _append_log_txt(f"🔄 LWM AKTIF: {symbol} AI BUY engellendi (LWM re-entry bekleniyor) | keys={tracking_keys[:3]}")
                    return
            except Exception as e:
                _append_log_txt(f"⚠️ LWM auto_trade kontrol hatası ({symbol}): {e}")
        
        # ✅ v10.7 FIX: Global timestamp kontrolü (st.session_state thread-safe değil!)
        # Bu kontrol auto_trade'in EN BAŞINDA yapılmalı
        with _global_positions_lock:
            last_buy_timestamps = _GLOBAL_DATA_STORE.get("last_buy_timestamps", {})
            last_buy_time = last_buy_timestamps.get(symbol, 0)
            current_time = time.time()
            
            # ✅ v52 FIX: Cooldown değerini global_settings'ten oku (UI ayarı)
            cooldown_seconds = bot_settings.get("cooldown_seconds", 60)
            
            # COOLDOWN kontrolü
            if current_time - last_buy_time < cooldown_seconds:
                _append_log_txt(f"⏳ COOLDOWN (auto_trade): {symbol} BUY engellendi (son işlemden {current_time - last_buy_time:.1f}s geçti, cooldown: {cooldown_seconds}s)")
                return
            
            # ✅ v53.49: Kayıp bazlı dinamik cooldown kontrolü
            is_loss_blocked, remaining_sec, loss_info = _check_loss_cooldown(symbol)
            if is_loss_blocked:
                loss_pct = loss_info.get("loss_pct", 0)
                _append_log_txt(f"🛡️ LOSS_COOLDOWN (auto_trade): {symbol} BUY engellendi (önceki kayıp: {loss_pct:+.2f}%, {remaining_sec}s kaldı)")
                return
            
            # Quote bakiye yetersiz ban kontrolü (60 saniye ban)
            quote_ban_until = _GLOBAL_DATA_STORE.get("quote_insufficient_ban", {}).get(symbol, 0)
            if current_time < quote_ban_until:
                remaining = quote_ban_until - current_time
                _append_log_txt(f"🚫 QUOTE BAN: {symbol} BUY engellendi (bakiye yetersiz, {remaining:.0f}s kaldı)")
                return
            
            # Timestamp'i HEMEN güncelle (diğer thread'ler görsün)
            if "last_buy_timestamps" not in _GLOBAL_DATA_STORE:
                _GLOBAL_DATA_STORE["last_buy_timestamps"] = {}
            _GLOBAL_DATA_STORE["last_buy_timestamps"][symbol] = current_time
        
        # +++ YENİ EKLENDİ: MAKSİMUM POZİSYON LİMİT KONTROLÜ +++
        # ✅ CRITICAL FIX: Reserve slot atomically to prevent TOCTOU race
        reserved_slot = False
        with _global_positions_lock:
            current_pos_count = len(_GLOBAL_DATA_STORE["positions"])
            
            # Ayarlardan maksimum limiti oku (varsayılan: 3)
            max_pos_limit = bot_settings.get("max_open_positions", 3)
            
            if current_pos_count >= max_pos_limit:
                _append_log_txt(f"SİNYAL (ENGEL): {symbol} BUY sinyali, maks. pozisyon limitine ({max_pos_limit}) ulaşıldığı için engellendi.")
                return  # Yeni alım yapma
            
            # ✅ v10.3 FIX: Önce mevcut pozisyonu kontrol et (RESERVING dahil TÜM status'lar)
            existing = _GLOBAL_DATA_STORE["positions"].get(symbol, {})
            existing_status = existing.get("status")
            existing_side = existing.get("side")
            
            # Aktif pozisyon varsa (OPEN, CLOSING, UPDATING_SL, FAILED_CLOSE) → BUY engelle
            if existing_side == "LONG" and existing_status in ("OPEN", "CLOSING", "UPDATING_SL", "FAILED_CLOSE"):
                _append_log_txt(f"SİNYAL (ENGEL): {symbol} BUY sinyali, zaten '{existing_status}' durumunda LONG pozisyon var.")
                return
            
            # RESERVING durumunda başka thread işliyor → bekle
            if existing_status == "RESERVING":
                # Check if reservation expired (30 seconds timeout)
                if time.time() - existing.get("reserved_at", 0) < 30:
                    _append_log_txt(f"⚠️ RACE CONDITION PREVENTED: {symbol} already being processed by another thread")
                    return  # Another thread is processing this symbol
                else:
                    _append_log_txt(f"🔓 EXPIRED RESERVATION: {symbol} reservation expired, taking over")
            
            _GLOBAL_DATA_STORE["positions"][symbol] = {
                "side": "PENDING_BUY",  # Special marker
                "status": "RESERVING",
                "reserved_at": time.time(),
                "thread_id": threading.current_thread().ident  # Track which thread reserved
            }
            reserved_slot = True
        # +++ YENİ KONTROL SONU +++
        
        try:
            # v10.3: Bu kontrol artık yukarıda yapıldığı için burada tekrar yapmaya gerek yok
            # Ama ek güvenlik için bırakıldı (thread-safety)
            with _global_positions_lock:
                current_position = _GLOBAL_DATA_STORE["positions"].get(symbol)
            
            # DÜZELTME: "CLOSING" (Kapanıyor) ve "UPDATING_SL" (Takip eden SL güncelleniyor) durumlarında da yeni alımı engelle
            current_status = current_position.get("status", "OPEN") if current_position else None
            
            if current_position and \
               current_position["side"] == "LONG" and \
               current_status in ("OPEN", "CLOSING", "UPDATING_SL", "FAILED_CLOSE"):
                
                _append_log_txt(f"SİNYAL (ENGEL): {symbol} için yeni BUY sinyali, zaten '{current_status}' durumunda bir pozisyon olduğu için engellendi.")
                # ✅ Release reserved slot
                with _global_positions_lock:
                    if _GLOBAL_DATA_STORE["positions"].get(symbol, {}).get("status") == "RESERVING":
                        _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                return
        
            trade_notional = get_trade_notional(symbol) # Bu fonksiyon bir önceki adımda düzeltildi
            
            # ✅ v76.1 YENİ: Dinamik Kayma Eşiği ile BUY
            note, log_row, retry_stats = dynamic_slip_retry_order(
                exchange=exchange, api_key=api_key, secret=secret,
                symbol=symbol, side="BUY",
                quote_or_notional=trade_notional, ref_px=ref_px,
                base_slip_thr_pct=dynamic_slip_base,
                retry_delay_sec=dynamic_slip_delay,
                enabled=dynamic_slip_enabled,
                force_live=False,
                client_order_id=client_order_id,
                bot_settings=bot_settings
            )
            
            # Retry stats loglama (her 10 işlemde 1)
            if retry_stats.get("attempts", 0) > 1 and random.randint(1, 10) == 1:
                _append_log_txt(f"📊 DYNAMIC_SLIP STATS: {symbol} | Attempts={retry_stats['attempts']} Level={retry_stats['passed_level']} Slip={retry_stats['final_slip_pct']:.3f}%")

            if log_row and log_row["ok"] == "🟢":
                # ✅ v40.4 BUG FIX: Pozisyon kaydı HER ZAMAN yapılmalı (SL/TP durumundan bağımsız)
                # Önceki bug: enable_sl_tp=False ise pozisyon hiç kaydedilmiyordu ve duplicate alım yapılıyordu!
                entry_price = D(log_row['avg_price'])
                
                # SL/TP değerleri (enable_sl_tp True ise hesapla, değilse None)
                if enable_sl_tp:
                    is_trailing_mode = (sl_tp_mode == "İz Süren Stop (Trailing SL)")
                    
                    # ✅ v8 DEBUG: Pozisyon açılışında SL/TP modunu logla
                    _append_log_txt(f"🔧 POS OPEN DEBUG: {symbol} - sl_tp_mode='{sl_tp_mode}' is_trailing={is_trailing_mode}")
                    
                    sl_pct_val = D(str(stop_loss_pct))/D(100); tp_pct_val = D(str(take_profit_pct))/D(100)
                    sl_price = entry_price * (D(1) - sl_pct_val)

                    if is_trailing_mode:
                        tp_price = entry_price
                        log_note_suffix = f"| TRAIL SL: {sl_price:.6f} (HWM: {tp_price:.6f})"
                    else:
                        tp_price = entry_price * (D(1) + tp_pct_val)
                        log_note_suffix = f"| SL: {sl_price:.6f} TP: {tp_price:.6f}"
                    
                    # ✅ v12.1 YENİ: Partial TP için ek bilgiler
                    if partial_tp_enabled and not is_trailing_mode:
                        tp1_price = entry_price * (D(1) + sl_pct_val * D(str(partial_tp1_mult)))
                        tp2_price = entry_price * (D(1) + sl_pct_val * D(str(partial_tp2_mult)))
                        log_note_suffix = f"| SL: {sl_price:.6f} TP1: {tp1_price:.6f} TP2: {tp2_price:.6f}"

                    new_pos = {
                        "side": "LONG", 
                        "entry_price": entry_price, 
                        "qty": D(log_row['executed_qty']),
                        "sl": sl_price, 
                        "tp": tp_price, 
                        "status": "OPEN",
                        "retry_count": 0,
                        "opened_at": time.time(),  # ✅ v93 FIX: FLAG_EXIT min_hold için
                        # ✅ v12.1 YENİ: Partial TP bilgileri
                        "partial_tp_enabled": partial_tp_enabled and not is_trailing_mode,
                        "partial_tp1_mult": partial_tp1_mult if partial_tp_enabled else None,
                        "partial_tp2_mult": partial_tp2_mult if partial_tp_enabled else None,
                        "partial_tp1_hit": False,
                        "original_sl_pct": float(stop_loss_pct),
                        "atr_sl_enabled": atr_sl_enabled
                    }

                    # v10 CRITICAL FIX: Final check before committing position
                    with _global_positions_lock:
                        # Check if another thread already created a real position
                        current = _GLOBAL_DATA_STORE["positions"].get(symbol, {})
                        if current.get("status") == "OPEN" and current.get("side") == "LONG":
                            _append_log_txt(f"⚠️ RACE CONDITION: {symbol} position already opened by another thread!")
                            return  # Abort, position already exists
                        
                        # Check if still our reservation
                        if current.get("thread_id") != threading.current_thread().ident:
                            _append_log_txt(f"⚠️ RESERVATION HIJACKED: {symbol} reservation taken by thread {current.get('thread_id')}")
                            return
                        
                        # All checks passed, commit the position
                        _GLOBAL_DATA_STORE["positions"][symbol] = new_pos
                        
                        # ✅ v10.10 FIX: Yeni pozisyon açıldı, silinmiş listesinden çıkar
                        with _deleted_positions_lock:
                            _DELETED_POSITIONS.discard(symbol)
                    
                    # v10 FIX: DRY-RUN pozisyonları DB'ye yazma
                    if not dry_run_state:
                        db_save_position(symbol, new_pos, priority=True)  # ✅ Pozisyon açılışı kritik - SENKRON
                        _append_log_txt(f"POZİSYON AÇILDI (GLOBAL/DB): {symbol} LONG @ {entry_price:.6f} {log_note_suffix}")
                        
                        # ✅ v17: Trade Analytics Entry
                        try:
                            score_result = st.session_state.get(f"_score_result_{symbol}", {})
                            raw_data = score_result.get("raw_data", {})
                            analytics = score_result.get("analytics", {})  # ✅ v40.2 NEW
                            regime = detect_market_regime(df_live) if 'df_live' in dir() and df_live is not None and len(df_live) > 50 else "unknown"
                            save_trade_analytics_entry(
                                symbol=symbol,
                                entry_price=float(entry_price),
                                entry_score=int(score_result.get("score", 50)),
                                rsi_15m=float(raw_data.get("15m", {}).get("rsi", 50)),  # ✅ v40.1 FIX: Doğru nested key
                                rsi_1h=float(raw_data.get("1h", {}).get("rsi", 50)),    # ✅ v40.1 FIX: Doğru nested key
                                rsi_4h=float(raw_data.get("4h", {}).get("rsi", 50)),    # ✅ v40.1 FIX: Doğru nested key
                                adx_15m=float(raw_data.get("15m", {}).get("adx", 25)),  # ✅ v40.1 NEW: ADX kaydı
                                adx_1h=float(raw_data.get("1h", {}).get("adx", 25)),    # ✅ v40.1 NEW: ADX kaydı
                                adx_4h=float(raw_data.get("4h", {}).get("adx", 25)),    # ✅ v40.1 NEW: ADX kaydı
                                macd_hist=float(analytics.get("macd_hist", 0)),         # ✅ v40.2 NEW
                                macd_rising=int(analytics.get("macd_rising", 0)),       # ✅ v40.2 NEW
                                volume_ratio=float(analytics.get("volume_ratio", 0)),   # ✅ v40.2 NEW
                                bb_position=float(analytics.get("bb_position", 0)),     # ✅ v40.2 NEW
                                ema_aligned=int(analytics.get("ema_aligned", 0)),       # ✅ v40.2 NEW
                                trend_score=float(analytics.get("trend_score", 0)),     # ✅ v40.2 NEW
                                reg_score=float(analytics.get("reg_score", 0)),         # ✅ v40.2 NEW
                                regime=regime,
                                trade_type="NORMAL",
                                sl_pct=float(stop_loss_pct),
                                tp_pct=float(take_profit_pct)
                            )
                        except Exception as e:
                            _append_log_txt(f"⚠️ Analytics Entry Error: {e}")
                        
                        # ✅ v38 FIX: Normal BUY başarılı olduğunda LWM takibini durdur
                        # Normal sinyal ile pozisyon açıldıysa LWM'nin beklemeye devam etmesine gerek yok
                        try:
                            if HAS_LWM_REENTRY:
                                lwm_mgr = get_lwm_manager()
                                if symbol in lwm_mgr.get_all_tracking():
                                    lwm_mgr.stop_tracking(symbol, "normal_buy")
                                    _append_log_txt(f"🛑 LWM DURDURULDU: {symbol} normal BUY ile pozisyon açıldı")
                        except Exception as e:
                            _append_log_txt(f"⚠️ LWM stop_tracking hatası (normal_buy): {e}")
                    else:
                        _append_log_txt(f"POZİSYON AÇILDI (DRY-RUN/RAM): {symbol} LONG @ {entry_price:.6f} {log_note_suffix}")
                        
                        # ✅ v38 FIX: DRY-RUN'da da LWM takibini durdur
                        try:
                            if HAS_LWM_REENTRY:
                                lwm_mgr = get_lwm_manager()
                                if symbol in lwm_mgr.get_all_tracking():
                                    lwm_mgr.stop_tracking(symbol, "normal_buy")
                                    _append_log_txt(f"🛑 LWM DURDURULDU: {symbol} normal BUY ile pozisyon açıldı (DRY-RUN)")
                        except Exception as e:
                            pass
                else:
                    # ✅ v40.4 BUG FIX: SL/TP kapalı olsa bile pozisyon MUTLAKA kaydedilmeli!
                    # Aksi halde duplicate alım yapılıyor ve pozisyon takip edilemiyor
                    log_note_suffix = "| SL/TP Takibi Kapalı"
                    
                    new_pos = {
                        "side": "LONG", 
                        "entry_price": entry_price, 
                        "qty": D(log_row['executed_qty']),
                        "sl": None,  # SL/TP kapalı
                        "tp": None,  # SL/TP kapalı
                        "status": "OPEN",
                        "retry_count": 0,
                        "opened_at": time.time(),  # ✅ v93 FIX: FLAG_EXIT min_hold için
                        "partial_tp_enabled": False,
                        "partial_tp1_mult": None,
                        "partial_tp2_mult": None,
                        "partial_tp1_hit": False,
                        "original_sl_pct": 0,
                        "atr_sl_enabled": False
                    }
                    
                    # Race condition kontrolü
                    with _global_positions_lock:
                        current = _GLOBAL_DATA_STORE["positions"].get(symbol, {})
                        if current.get("status") == "OPEN" and current.get("side") == "LONG":
                            _append_log_txt(f"⚠️ RACE CONDITION: {symbol} position already opened by another thread!")
                            return
                        
                        if current.get("thread_id") != threading.current_thread().ident:
                            _append_log_txt(f"⚠️ RESERVATION HIJACKED: {symbol} reservation taken by thread {current.get('thread_id')}")
                            return
                        
                        _GLOBAL_DATA_STORE["positions"][symbol] = new_pos
                        
                        with _deleted_positions_lock:
                            _DELETED_POSITIONS.discard(symbol)
                    
                    # DB'ye kaydet (DRY-RUN değilse)
                    if not dry_run_state:
                        db_save_position(symbol, new_pos, priority=True)
                        _append_log_txt(f"POZİSYON AÇILDI (NO SL/TP): {symbol} LONG @ {entry_price:.6f} {log_note_suffix}")
                        
                        # ✅ v45 FIX: SL/TP kapalı olsa bile Trade Analytics Entry kaydet
                        try:
                            score_result = st.session_state.get(f"_score_result_{symbol}", {})
                            raw_data = score_result.get("raw_data", {})
                            analytics = score_result.get("analytics", {})
                            regime = "unknown"
                            save_trade_analytics_entry(
                                symbol=symbol,
                                entry_price=float(entry_price),
                                entry_score=int(score_result.get("score", 50)),
                                rsi_15m=float(raw_data.get("15m", {}).get("rsi", 50)),
                                rsi_1h=float(raw_data.get("1h", {}).get("rsi", 50)),
                                rsi_4h=float(raw_data.get("4h", {}).get("rsi", 50)),
                                adx_15m=float(raw_data.get("15m", {}).get("adx", 25)),
                                adx_1h=float(raw_data.get("1h", {}).get("adx", 25)),
                                adx_4h=float(raw_data.get("4h", {}).get("adx", 25)),
                                macd_hist=float(analytics.get("macd_hist", 0)),
                                macd_rising=int(analytics.get("macd_rising", 0)),
                                volume_ratio=float(analytics.get("volume_ratio", 0)),
                                bb_position=float(analytics.get("bb_position", 0)),
                                ema_aligned=int(analytics.get("ema_aligned", 0)),
                                trend_score=float(analytics.get("trend_score", 0)),
                                reg_score=float(analytics.get("reg_score", 0)),
                                regime=regime,
                                trade_type="NO_SLTP",
                                sl_pct=0,
                                tp_pct=0
                            )
                        except Exception as e:
                            _append_log_txt(f"⚠️ Analytics Entry Error (NO SL/TP): {e}")
                    else:
                        _append_log_txt(f"POZİSYON AÇILDI (DRY-RUN/NO SL/TP): {symbol} LONG @ {entry_price:.6f} {log_note_suffix}")
                    
                msg = f"🟢 {symbol} ALIŞ\n"
                msg += f"💰 {float(log_row['avg_price']):.6f} | Kayma: {float(log_row['slippage_pct']):.2f}%"
                send_telegram(msg); send_webhook({"symbol":symbol,"side":signal,"price":log_row['avg_price'], "status": "OPEN"})
            else:
                # ✅ v10.7 FIX: Quote bakiye yetersiz = 60 saniye ban
                if log_row and log_row.get("note") and "Quote bakiye yetersiz" in str(log_row.get("note", "")):
                    with _global_positions_lock:
                        if "quote_insufficient_ban" not in _GLOBAL_DATA_STORE:
                            _GLOBAL_DATA_STORE["quote_insufficient_ban"] = {}
                        _GLOBAL_DATA_STORE["quote_insufficient_ban"][symbol] = time.time() + 60  # 60 saniye ban
                        _append_log_txt(f"🚫 QUOTE BAN SET: {symbol} - 60 saniye boyunca BUY engellendi (bakiye yetersiz)")
                    
                    # Reserved slot'u serbest bırak
                    if reserved_slot:
                        with _global_positions_lock:
                            if _GLOBAL_DATA_STORE["positions"].get(symbol, {}).get("status") == "RESERVING":
                                _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                    return
                
                # ✅ v10.2 FIX: PARTIAL FILL RECOVERY
                # Order başarısız olsa bile Binance'de bakiye olabilir (önceki kısmi fill'lerden)
                # Bu bakiyeyi pozisyon olarak kaydedelim
                if reserved_slot:
                    try:
                        # ✅ v10.8 FIX: Önce DB'de pozisyon var mı kontrol et
                        # Eğer varsa PARTIAL FILL RECOVERY yapma (döngü önleme)
                        try:
                            with get_db_conn() as conn:
                                c = conn.cursor()
                                c.execute("SELECT COUNT(*) FROM positions WHERE symbol=? AND status='OPEN'", (symbol,))
                                existing_count = c.fetchone()[0]
                                if existing_count > 0:
                                    _append_log_txt(f"⏭️ PARTIAL FILL SKIP: {symbol} - DB'de zaten OPEN pozisyon var")
                                    # Slot'u serbest bırak
                                    with _global_positions_lock:
                                        if _GLOBAL_DATA_STORE["positions"].get(symbol, {}).get("status") == "RESERVING":
                                            _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                                    return
                        except Exception as db_err:
                            _append_log_txt(f"⚠️ DB check error: {db_err}")
                        
                        base_asset = symbol.replace("USDT", "").replace("BUSD", "").replace("USDC", "")
                        actual_balance = get_balance(exchange, api_key, secret, base_asset)
                        
                        if actual_balance and actual_balance > 0:
                            # Min notional kontrolü
                            current_price = D(str(fetch_last_price(exchange, symbol) or 0))
                            notional_value = actual_balance * current_price if current_price > 0 else D(0)
                            
                            step, min_qty, _, min_notional = get_symbol_filters(exchange, symbol)
                            
                            if notional_value >= (min_notional or D("5")) and actual_balance >= (min_qty or D("0")):
                                # ✅ Kısmi fill var! Pozisyon olarak kaydet
                                _append_log_txt(f"🔄 PARTIAL FILL RECOVERY: {symbol} - {actual_balance} adet bulundu (${notional_value:.2f})")
                                
                                if enable_sl_tp:
                                    entry_price = current_price  # Ortalama fiyat bilinmiyor, güncel fiyatı kullan
                                    is_trailing_mode = (sl_tp_mode == "İz Süren Stop (Trailing SL)")
                                    sl_pct_val = D(str(stop_loss_pct))/D(100)
                                    tp_pct_val = D(str(take_profit_pct))/D(100)
                                    sl_price = entry_price * (D(1) - sl_pct_val)
                                    
                                    if is_trailing_mode:
                                        tp_price = entry_price
                                        log_note_suffix = f"| TRAIL SL: {sl_price:.6f} (HWM: {tp_price:.6f})"
                                    else:
                                        tp_price = entry_price * (D(1) + tp_pct_val)
                                        log_note_suffix = f"| SL: {sl_price:.6f} TP: {tp_price:.6f}"
                                    
                                    recovered_pos = {
                                        "side": "LONG",
                                        "entry_price": entry_price,
                                        "qty": actual_balance,
                                        "sl": sl_price,
                                        "tp": tp_price,
                                        "status": "OPEN",
                                        "retry_count": 0,
                                        "opened_at": time.time()  # ✅ v93 FIX: FLAG_EXIT min_hold için
                                    }
                                    
                                    with _global_positions_lock:
                                        _GLOBAL_DATA_STORE["positions"][symbol] = recovered_pos
                                    
                                    if not dry_run_state:
                                        db_save_position(symbol, recovered_pos, priority=True)
                                        _append_log_txt(f"✅ PARTIAL FILL SAVED: {symbol} LONG @ {entry_price:.6f} qty={actual_balance} {log_note_suffix}")
                                    else:
                                        _append_log_txt(f"✅ PARTIAL FILL SAVED (DRY-RUN): {symbol} LONG @ {entry_price:.6f} qty={actual_balance}")
                                    
                                    # Telegram bildirimi
                                    msg = f"**🔄 PARTIAL FILL RECOVERY - {symbol}**\n"
                                    msg += f"Miktar: {actual_balance}\nFiyat: {entry_price:.6f}\n"
                                    send_telegram(msg)
                                    return  # Pozisyon kurtarıldı, slot release yapma
                            else:
                                _append_log_txt(f"⚠️ PARTIAL FILL TOO SMALL: {symbol} - {actual_balance} adet (${notional_value:.2f}) min notional altında")
                    except Exception as e:
                        _append_log_txt(f"⚠️ PARTIAL FILL CHECK ERROR: {symbol} - {e}")
                    
                    # Kısmi fill yoksa veya çok küçükse, slot'u serbest bırak
                    with _global_positions_lock:
                        if _GLOBAL_DATA_STORE["positions"].get(symbol, {}).get("status") == "RESERVING":
                            _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                            _append_log_txt(f"🔓 SLOT RELEASED: {symbol} order failed, reserved slot freed")
        
        except Exception as e:
            # ✅ EXCEPTION: Release reserved slot
            _append_log_txt(f"⚠️ BUY ORDER EXCEPTION: {symbol} - {e}")
            if reserved_slot:
                with _global_positions_lock:
                    current = _GLOBAL_DATA_STORE["positions"].get(symbol, {})
                    # Only release if it's still our reservation
                    if (current.get("status") == "RESERVING" and 
                        current.get("thread_id") == threading.current_thread().ident):
                        _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                        _append_log_txt(f"🔓 SLOT RELEASED: {symbol} exception occurred, reserved slot freed")
                    else:
                        _append_log_txt(f"⚠️ SLOT NOT RELEASED: {symbol} reservation owned by thread {current.get('thread_id')}")
        return
    
    # ... (Fonksiyonun SELL kısmı devam ediyor, orada bir değişiklik yok) ...

    if signal == "SELL":
        if not current_position or current_position["side"] != "LONG":
            return
        
        # ✅ v10.18 CRITICAL FIX: İLK İŞ = Status'u CLOSING yap!
        # Bu sayede başka UI refresh geldiğinde tekrar tetiklenmez
        with _global_positions_lock:
            if symbol in _GLOBAL_DATA_STORE["positions"]:
                current_status = _GLOBAL_DATA_STORE["positions"][symbol].get("status", "OPEN")
                if current_status in ("CLOSING", "CLOSED"):
                    _append_log_txt(f"⏭️ SELL SKIP: {symbol} zaten {current_status} durumunda")
                    return
                _GLOBAL_DATA_STORE["positions"][symbol]["status"] = "CLOSING"
                _append_log_txt(f"🔒 STATUS: {symbol} OPEN → CLOSING")
            else:
                _append_log_txt(f"⚠️ SELL SKIP: {symbol} RAM'de pozisyon yok")
                return
        
        # DB'yi de güncelle (async değil, senkron)
        try:
            with get_db_conn() as conn:
                c = conn.cursor()
                c.execute("UPDATE positions SET status='CLOSING' WHERE symbol=?", (symbol,))
                conn.commit()
        except Exception as e:
            _append_log_txt(f"⚠️ DB CLOSING update failed: {e}")
            
        # --- DÜZELTME BAŞLANGICI ---
        # Satılacak miktarı pozisyondan al
        position_quantity = current_position.get('qty', D(0))
        
        # ✅ CRITICAL: Clamp to wallet balance to prevent "insufficient balance" errors
        # DB'deki miktar ile exchange bakiyesi arasında fark olabilir (komisyon, kısmi satış vs.)
        try:
            # Extract base asset from symbol (e.g., BTCUSDT -> BTC)
            base_asset = symbol.replace("USDT", "").replace("BUSD", "").replace("USDC", "")
            wallet_balance = get_balance(exchange, api_key, secret, base_asset)
            
            if wallet_balance and wallet_balance > 0:
                # ✅ v10.15 FIX: 0.999 çarpanını kaldır - dust bırakıyordu
                max_sellable = wallet_balance  # Tüm bakiyeyi kullan
                
                if position_quantity > max_sellable:
                    _append_log_txt(f"⚠️ WALLET CLAMP: {symbol} DB qty={position_quantity:.6f} > wallet={wallet_balance:.6f}, using {max_sellable:.6f}")
                    position_quantity = max_sellable
                elif wallet_balance > position_quantity * D('1.05'):  # Wallet %5'ten fazla büyükse
                    # ✅ v10.2 FIX: Wallet'ta DB'den fazla var - muhtemelen kısmi fill'den kalan
                    # Tüm wallet'ı sat (bizim açtığımız pozisyonun tamamı)
                    _append_log_txt(f"⚠️ WALLET EXCESS: {symbol} wallet={wallet_balance:.6f} > DB qty={position_quantity:.6f}")
                    _append_log_txt(f"🔄 SELLING ALL: {symbol} - Tüm wallet bakiyesi satılacak ({max_sellable:.6f} adet)")
                    position_quantity = max_sellable
            else:
                _append_log_txt(f"⚠️ Could not fetch wallet balance for {base_asset}, using DB quantity")
        except Exception as e:
            _append_log_txt(f"⚠️ Wallet balance check failed: {e}, using DB quantity")
        # --- DÜZELTME SONU ---
            
        _append_log_txt(f"SİNYAL: {symbol} için SELL sinyali geldi, LONG pozisyon ({position_quantity} adet) kapatılıyor...")
        note, log_row = place_market_order_and_wait(exchange, api_key, secret, symbol, "SELL",
                                                    quote_or_notional=position_quantity, # <-- DEĞİŞİKLİK: D(0) yerine position_quantity
                                                    ref_px=ref_px,
                                                    slip_block_thr=slip_thr, force_live=False,
                                                    client_order_id=client_order_id)

        if log_row and log_row["ok"] == "🟢":
            with _global_positions_lock: 
                _GLOBAL_DATA_STORE["positions"].pop(symbol, None)

            db_close_position(symbol)
            _append_log_txt(f"POZİSYON KAPATILDI (GLOBAL/DB): {symbol} (Sinyal ile)")
            
            entry_price = current_position.get('entry_price', D(0))
            pnl_pct = D(0)
            pnl_emoji = "💵"
            if entry_price > 0:
                exit_price = D(log_row['avg_price']); pnl_pct = (exit_price - entry_price) / entry_price * D(100)
                pnl_emoji = "💰" if pnl_pct >= 0 else "💸"
            msg = f"🔴 {symbol} SATIŞ\n"
            msg += f"📈 {float(entry_price):.6f} → {float(log_row['avg_price']):.6f}\n"
            msg += f"{pnl_emoji} {pnl_pct:+.2f}%"
            send_telegram(msg); send_webhook({"symbol":symbol,"side":signal,"price":log_row['avg_price'], "status": "CLOSE", "pnl_pct": f"{pnl_pct:.2f}"})
            
            # ✅ v45 FIX: SELL sinyali ile kapatmada da Trade Analytics Close
            try:
                close_trade_analytics(symbol, float(log_row['avg_price']), "SIGNAL_EXIT")
            except Exception as e:
                _append_log_txt(f"⚠️ Analytics Close Error (SIGNAL): {e}")
            
            # ✅ v4 YENİ: SELL sinyali sonrası LWM takibi başlat
            # v70: Debug log kaldırıldı
            if HAS_LWM_REENTRY:
                try:
                    lwm_mgr = get_lwm_manager()
                    if lwm_mgr.config.get("sell_enabled", False):
                        exit_price = D(str(log_row['avg_price']))
                        # ✅ v38 FIX: Score Engine modunda score_values kullan (v9'daki bug düzeltildi)
                        last_p_up = 0.5  # Varsayılan
                        try:
                            with _global_settings_lock:
                                ai_mode = _GLOBAL_DATA_STORE.get("settings", {}).get("ai_mode", "Score Engine (MTF)")
                                
                                if ai_mode == "Score Engine (MTF)":
                                    # Score Engine: SKOR değerini 0-1 arasına normalize et
                                    score_results = _GLOBAL_DATA_STORE.get("score_values", {})
                                    score_val = score_results.get(symbol, 50)
                                    last_p_up = score_val / 100.0
                                    # v70: Debug log kaldırıldı
                                else:
                                    # XGBoost modları: P_UP değerini kullan
                                    pup_values = _GLOBAL_DATA_STORE.get("pup_values", {})
                                    last_p_up = pup_values.get(symbol, 0.5)
                                    # v70: Debug log kaldırıldı
                        except Exception as e:
                            _append_log_txt(f"⚠️ LWM SELL P_UP/Skor okuma hatası: {e}")
                        
                        # ✅ v40.3 FIX: Her zaman düşüş bekle (source ne olursa olsun)
                        skip_waiting = False
                        
                        success, reason = lwm_mgr.start_tracking(
                            symbol=symbol,
                            sl_exit_price=exit_price,
                            current_pup=last_p_up,
                            entry_price=entry_price,
                            skip_waiting_drop=skip_waiting
                        )
                        if success:
                            _append_log_txt(f"🔄 LWM SELL: {symbol} SELL sonrası takip başlatıldı @ {exit_price:.6f} (WAITING_DROP)")
                        else:
                            _append_log_txt(f"⚠️ LWM SELL: {symbol} takip başlatılamadı (sebep: {reason})")
                    else:
                        _append_log_txt(f"⚠️ LWM SELL: {symbol} 'SELL Sonrası LWM' checkbox kapalı, atlanıyor")
                except Exception as e:
                    _append_log_txt(f"⚠️ LWM SELL start_tracking hatası: {e}")
            else:
                _append_log_txt(f"⚠️ LWM SELL: {symbol} HAS_LWM_REENTRY=False, atlanıyor")
        
        else:
            is_insufficient_balance = note and ("bakiye yetersiz" in note.lower() or "insufficient" in note.lower() or "elde: 0" in note.lower())
            # YENİ EKLENEN KONTROL
            is_min_notional_fail = note and ("min notional şartı" in note.lower() and "sell atlandı" in note.lower())

            if is_insufficient_balance or is_min_notional_fail:
                log_reason = "Bakiye Yetersiz" if is_insufficient_balance else "Min Notional Hatası"
                _append_log_txt(f"SİNYAL (SENKRONİZASYON): {symbol} 'SELL' sinyali BAŞARISIZ ({log_reason}). Pozisyon zaten kapalı, DB'den temizleniyor.")
                
                # ✅ v10.10 FIX: Önce DB, sonra RAM (doğru sıralama)
                db_close_position(symbol)
                with _global_positions_lock:
                    _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
                # Telegram mesajı kaldırıldı - gereksiz bildirim
            
            else:
                # ✅ v10.18 FIX: SELL başarısız, status'u OPEN'a geri döndür (tekrar denenebilsin)
                _append_log_txt(f"SİNYAL (HATA): {symbol} 'SELL' sinyali BAŞARISIZ! (Hata: {note}). Status OPEN'a döndürülüyor.")
                with _global_positions_lock:
                    if symbol in _GLOBAL_DATA_STORE["positions"]:
                        _GLOBAL_DATA_STORE["positions"][symbol]["status"] = "OPEN"
                try:
                    with get_db_conn() as conn:
                        c = conn.cursor()
                        c.execute("UPDATE positions SET status='OPEN' WHERE symbol=?", (symbol,))
                        conn.commit()
                except Exception as e:
                    _append_log_txt(f"⚠️ DB OPEN rollback failed: {e}")

def check_positions_for_sl_tp_REST(data_results: dict):
    # ✅ DÜZELTME 3: Ayarları _GLOBAL_DATA_STORE'dan oku (st.session_state yerine)
    with _global_settings_lock:
        bot_settings = _GLOBAL_DATA_STORE.get("settings", {})
    
    if not bot_settings.get("enable_sl_tp", False):
        return

    with _global_positions_lock:
        # ✅ BUG FIX: Sadece OPEN ve UPDATING_SL pozisyonlarını kontrol et (CLOSING değil!)
        positions_to_check_symbols = [
            s for s, p in _GLOBAL_DATA_STORE["positions"].items() 
            if p.get("status", "OPEN") in ("OPEN", "UPDATING_SL")
        ]
    
    if not positions_to_check_symbols:
        return

    for symbol in positions_to_check_symbols:
        _, live_price_float = data_results.get(symbol, (None, None))
        if live_price_float is None or live_price_float <= 0:
            continue
            
        live_price = D(str(live_price_float))
        
        # YENİ MERKEZİ FONKSİYONU ÇAĞIR
        pos_to_close, pos_to_update_db = _evaluate_position_sl_tp(symbol, live_price, source="REST")
    
        # ✅ CLOSE İŞLEMİ: Senkron ve priority
        if pos_to_close:
            db_save_position(symbol, pos_to_close, priority=True)  # SENKRON YAZIM
            
            _append_log_txt(f"🔒 ORDER SUBMITTED: {symbol} close order (UI check, status=CLOSING)")
            
            # ✅ P0 FIX #2: Use thread pool
            _ORDER_EXECUTOR.submit(
                _execute_sl_tp_order,
                symbol, pos_to_close, pos_to_close['close_reason'], live_price
            )
            
        # ✅ FIX #3c: TRAILING SL GÜNCELLEME - SYNC for UPDATING_SL
        elif pos_to_update_db:
            # ✅ CRITICAL: SYNC write for UPDATING_SL (crash safety)
            current_status = pos_to_update_db.get("status", "OPEN")
            if current_status == "UPDATING_SL":
                db_save_position(symbol, pos_to_update_db, priority=True)  # SYNC!
            else:
                db_save_position(symbol, pos_to_update_db, priority=False)  # ASYNC OK
            
            # Status'u hemen OPEN'a döndür (hafızada) - AFTER sync write
            with _global_positions_lock:
                pos_latest = _GLOBAL_DATA_STORE["positions"].get(symbol)
                if pos_latest and pos_latest.get("status") == "UPDATING_SL":
                    # ✅ FORMAL VERIFICATION FIX-A: Use copy to avoid mutation
                    updated_pos = pos_latest.copy()
                    updated_pos["status"] = "OPEN"
                    _GLOBAL_DATA_STORE["positions"][symbol] = updated_pos
    
    # ✅ Loop ends here - all positions processed

def sync_settings_to_global():
    global_settings = {}
    # config_to_save = {} # Bu satıra gerek yok, doğrudan global_settings'i oluşturalım

    try:
        # --- TÜM AYARLARI BURADA TOPLA ---
        global_settings["dry_run"] = st.session_state.get("dry_run", True)
        global_settings["api_key_input"] = st.session_state.get("api_key_input")
        global_settings["secret_input"] = st.session_state.get("secret_input")
        global_settings["exchange"] = st.session_state.get("exchange")
        global_settings["enable_telegram_checkbox"] = st.session_state.get("enable_telegram_checkbox", False)
        global_settings["telegram_token_input"] = st.session_state.get("telegram_token_input")
        global_settings["telegram_chat_id_input"] = st.session_state.get("telegram_chat_id_input")
        global_settings["webhook_url"] = st.session_state.get("webhook_url")
        
        # SL/TP Ayarları
        global_settings["enable_sl_tp"] = st.session_state.get("enable_sl_tp", False)
        global_settings["sl_tp_mode_radio"] = st.session_state.get("sl_tp_mode_radio", "Sabit SL/TP")
        global_settings["sl_pct"] = st.session_state.get("sl_pct", 0.03)
        global_settings["tp_pct"] = st.session_state.get("tp_pct", 3.0)
        
        # ✅ v12.1 YENİ: ATR-based Dynamic SL/TP
        global_settings["atr_sl_enabled"] = st.session_state.get("atr_sl_enabled", False)
        global_settings["atr_sl_mult"] = st.session_state.get("atr_sl_mult", 3.5)  # v52 GOLD
        global_settings["atr_tp_mult"] = st.session_state.get("atr_tp_mult", 3.0)
        # ✅ v8 YENİ: Akıllı Preset ve Override
        global_settings["smart_preset_enabled"] = st.session_state.get("smart_preset_enabled", True)
        global_settings["coin_sltp_overrides"] = st.session_state.get("coin_sltp_overrides", {})
        global_settings["atr_tp_mult"] = st.session_state.get("atr_tp_mult", 3.0)
        
        # ✅ v12.1 YENİ: Partial Take Profit
        global_settings["partial_tp_enabled"] = st.session_state.get("partial_tp_enabled", False)
        global_settings["partial_tp1_mult"] = st.session_state.get("partial_tp1_mult", 1.5)
        global_settings["partial_tp2_mult"] = st.session_state.get("partial_tp2_mult", 3.0)
        
        # ✅ v12.1 YENİ: Smart Exit (Akıllı Çıkış) - Kademeli RSI
        global_settings["smart_exit_enabled"] = st.session_state.get("smart_exit_enabled", False)
        global_settings["smart_exit_auto"] = st.session_state.get("smart_exit_auto", False)
        global_settings["rsi_climax"] = st.session_state.get("rsi_climax", 85)
        global_settings["rsi_danger"] = st.session_state.get("rsi_danger", 80)
        global_settings["rsi_warning"] = st.session_state.get("rsi_warning", 70)
        global_settings["bb_exit_pct"] = st.session_state.get("bb_exit_pct", 2.0)
        global_settings["volume_climax_mult"] = st.session_state.get("volume_climax_mult", 3.0)
        global_settings["volume_climax_auto"] = st.session_state.get("volume_climax_auto", False)  # v16: Volume Climax otomatik satış
        
        # ✅ v91 YENİ: FLAG_EXIT
        global_settings["flag_exit_enabled"] = st.session_state.get("flag_exit_enabled", False)
        
        # ✅ v12.1 YENİ: Volatilite-bazlı Position Sizing
        global_settings["vol_sizing_enabled"] = st.session_state.get("vol_sizing_enabled", False)
        global_settings["smart_sizing_enabled"] = st.session_state.get("smart_sizing_enabled", False)  # ✅ v17
        global_settings["kill_switch_enabled"] = st.session_state.get("kill_switch_enabled", False)  # ✅ v17
        global_settings["base_risk_pct"] = st.session_state.get("base_risk_pct", 2.0)
        
        # Trade Ayarları
        global_settings["trade_amount_type"] = st.session_state.get("trade_amount_type", "Sabit Miktar")
        global_settings["trade_amount_pct"] = st.session_state.get("trade_amount_pct", 10.0)
        global_settings["trade_amount_fixed"] = st.session_state.get("trade_amount_fixed", 50.0)
        global_settings["slip_block_thr_pct"] = st.session_state.get("slip_block_thr_pct", 0.5)
        
        # ✅ v76.1 YENİ: Dinamik Kayma Eşiği parametreleri
        global_settings["dynamic_slip_enabled"] = st.session_state.get("dynamic_slip_enabled", True)
        global_settings["dynamic_slip_base"] = st.session_state.get("dynamic_slip_base", 0.05)
        global_settings["dynamic_slip_delay"] = st.session_state.get("dynamic_slip_delay", 5.0)
        
        # +++ YENİ EKLENDİ +++
        global_settings["max_open_positions"] = st.session_state.get("max_open_positions", 3)
        # +++ YENİ EKLENDİ SONU +++
        
        # AI Ayarları (Kritik eksik kısımlar)
        global_settings["use_ai"] = st.session_state.get("use_ai", True)
        global_settings["ai_mode"] = st.session_state.get("ai_mode", "ZigZag + AI onay")
        global_settings["ai_train_mode"] = st.session_state.get("ai_train_mode", "Riskli (300 Bar)")
        global_settings["ai_thr_mode"] = st.session_state.get("ai_thr_mode", "Otomatik (ADX/EMA/ATR)")
        global_settings["ai_buy_thr"] = st.session_state.get("ai_buy_thr", 0.80)
        global_settings["ai_sell_thr"] = st.session_state.get("ai_sell_thr", 0.70)
        global_settings["ai_train_bars"] = st.session_state.get("ai_train_bars", 8000)
        global_settings["ai_intrabar"] = st.session_state.get("ai_intrabar", False)  # ✅ v10.18
        global_settings["regime_filter"] = st.session_state.get("regime_filter", False)  # ✅ v4
        global_settings["adx_threshold"] = st.session_state.get("adx_threshold", 25)  # ✅ v12
        global_settings["low_adx_block"] = st.session_state.get("low_adx_block", False)  # ✅ v32 YENİ
        global_settings["macd_rising_filter"] = st.session_state.get("macd_rising_filter", True)  # ✅ v76.1: default AÇIK
        global_settings["mtf_filter"] = st.session_state.get("mtf_filter", False)  # ✅ v12.1
        global_settings["smc_filter"] = st.session_state.get("smc_filter", False)  # ✅ v12.1 SMC
        global_settings["smc_min_strength"] = st.session_state.get("smc_min_strength", 1)  # ✅ v12.1 SMC
        global_settings["smc_exit_filter"] = st.session_state.get("smc_exit_filter", "0 - Kapalı (EXIT'e karışma)")  # ✅ v28 SMC Exit
        global_settings["sentiment_filter"] = st.session_state.get("sentiment_filter", False)  # ✅ v12.1 Sentiment
        global_settings["mtf_ema_period"] = st.session_state.get("mtf_ema_period", 200)  # ✅ v12.1 (Kurumsal standart)
        
        # ✅ v52 FIX: interval_select (Bar Aralığı) - LWM MTF için gerekli
        global_settings["interval_select"] = st.session_state.get("interval_select", "15dk")
        
        # Watchlist ve WS Ayarları (Kritik eksik kısımlar)
        global_settings["watchlist"] = st.session_state.get("watchlist", ["BTCTRY", "ETHUSDT", "SOLUSDT"])
        global_settings["use_ws"] = st.session_state.get("use_ws", True)
        
        # ✅ v30 YENİ: Cooldown
        global_settings["cooldown_seconds"] = st.session_state.get("cooldown_seconds", 60)
        
        # ✅ v31 YENİ: Confluence Scoring
        global_settings["confluence_enabled"] = st.session_state.get("confluence_enabled", True)
        global_settings["min_buy_score"] = st.session_state.get("min_buy_score", 70)   # v52 GOLD: 50→70
        global_settings["min_sell_score"] = st.session_state.get("min_sell_score", 50)
        
        # ✅ v17 YENİ: Skor Motoru Ayarları
        global_settings["include_open_candle"] = st.session_state.get("include_open_candle", True)
        global_settings["bar_sync_mode"] = st.session_state.get("bar_sync_mode", False)  # ✅ v93 YENİ
        global_settings["rsi_method"] = st.session_state.get("rsi_method", "sma")
        global_settings["score_enter"] = st.session_state.get("score_enter", 60)
        global_settings["score_exit"] = st.session_state.get("score_exit", 60)
        global_settings["score_hold"] = st.session_state.get("score_hold", 55)
        global_settings["score_panic"] = st.session_state.get("score_panic", 25)
        global_settings["score_w_4h"] = st.session_state.get("score_w_4h", 0.35)
        global_settings["score_w_1h"] = st.session_state.get("score_w_1h", 0.35)
        global_settings["score_w_15m"] = st.session_state.get("score_w_15m", 0.30)
        global_settings["enter_rsi_15m_min"] = st.session_state.get("enter_rsi_15m_min", 40)  # v29
        global_settings["enter_rsi_15m_max"] = st.session_state.get("enter_rsi_15m_max", 85)  # ✅ v76.1: 75→85
        global_settings["enter_rsi_1h_min"] = st.session_state.get("enter_rsi_1h_min", 65)
        global_settings["enter_rsi_4h_min"] = st.session_state.get("enter_rsi_4h_min", 45)
        global_settings["exit_rsi_15m_max"] = st.session_state.get("exit_rsi_15m_max", 75)  # v29
        global_settings["exit_rsi_1h_max"] = st.session_state.get("exit_rsi_1h_max", 65)
        
        # ✅ v74 UPDATE: Candle Patterns Parametreleri
        global_settings["candle_enabled"] = st.session_state.get("candle_enabled", True)
        global_settings["candle_version"] = st.session_state.get("candle_version", 2)  # ✅ v74: Default v2
        global_settings["candle_min_tier"] = st.session_state.get("candle_min_tier", 3)
        global_settings["candle_min_strength"] = st.session_state.get("candle_min_strength", 0.5)
        global_settings["divergence_enabled"] = st.session_state.get("divergence_enabled", True)
        global_settings["divergence_lookback"] = st.session_state.get("divergence_lookback", 20)
        global_settings["divergence_threshold"] = st.session_state.get("divergence_threshold", 20)
        global_settings["volume_spike_enabled"] = st.session_state.get("volume_spike_enabled", True)
        global_settings["volume_spike_threshold"] = st.session_state.get("volume_spike_threshold", 1.0)
        global_settings["volume_spike_lookback"] = st.session_state.get("volume_spike_lookback", 20)
        global_settings["stm_enabled"] = st.session_state.get("stm_enabled", True)
        global_settings["stm_lookback"] = st.session_state.get("stm_lookback", 7)
        global_settings["stm_threshold"] = st.session_state.get("stm_threshold", 1.0)
        global_settings["shadow_trading_enabled"] = st.session_state.get("shadow_trading_enabled", True)
        global_settings["momentum_filter_enabled"] = st.session_state.get("momentum_filter_enabled", True)  # ✅ v75: AÇIK
        
        # ✅ v53.51 YENİ: Loss Cooldown Parametreleri
        global_settings["loss_cooldown_enabled"] = st.session_state.get("loss_cooldown_enabled", True)
        global_settings["loss_cd_small_threshold"] = st.session_state.get("loss_cd_small_threshold", 0.5)
        global_settings["loss_cd_large_threshold"] = st.session_state.get("loss_cd_large_threshold", 1.0)
        global_settings["loss_cd_small_sec"] = st.session_state.get("loss_cd_small_sec", 300)
        global_settings["loss_cd_medium_sec"] = st.session_state.get("loss_cd_medium_sec", 600)
        global_settings["loss_cd_large_sec"] = st.session_state.get("loss_cd_large_sec", 900)
        
        # ✅ v50 YENİ: LWM Re-entry Settings - v75 OPTİMİZE
        global_settings["lwm_enabled"] = st.session_state.get("lwm_enabled_checkbox", True)  # ✅ v75: True
        global_settings["lwm_sell_enabled"] = st.session_state.get("lwm_sell_enabled_checkbox", True)  # ✅ v75: True
        global_settings["lwm_reentry_thr"] = st.session_state.get("lwm_reentry_thr", 0.7)  # ✅ v75: 0.7
        global_settings["lwm_min_drop"] = st.session_state.get("lwm_min_drop", 0.5)  # ✅ v75: 0.5
        global_settings["lwm_ai_min"] = st.session_state.get("lwm_ai_min", 0.20)  # ✅ v75: 0.20
        global_settings["lwm_max_reentry"] = st.session_state.get("lwm_max_reentry", 15)  # ✅ v75: 15
        global_settings["lwm_max_upside"] = st.session_state.get("lwm_max_upside", 3.0)  # ✅ v75: 3.0
        global_settings["lwm_use_filters"] = st.session_state.get("lwm_use_filters", False)  # ✅ v75: False
        # ✅ v53.67 YENİ: LWM Leading Gösterge Filtreleri
        global_settings["lwm_bullish_div_filter"] = st.session_state.get("lwm_bullish_div_filter", False)
        global_settings["lwm_buy_pressure_filter"] = st.session_state.get("lwm_buy_pressure_filter", False)
        global_settings["lwm_bullish_stm_filter"] = st.session_state.get("lwm_bullish_stm_filter", False)
        global_settings["lwm_bullish_candle_filter"] = st.session_state.get("lwm_bullish_candle_filter", False)
        # ✅ v95 YENİ: UI BUY Sinyali Filtresi
        global_settings["lwm_ui_buy_signal_filter"] = st.session_state.get("lwm_ui_buy_signal_filter", True)  # Default AÇIK

    except Exception as e:
        if "streamlit.runtime.scriptrunner.exceptions.MissingScriptRunContext" in str(e):
            pass
        else:
            _append_log_txt(f"HATA: Ayar senkronizasyonunda: {e}")
        return

    with _global_settings_lock:
        _GLOBAL_DATA_STORE["settings"] = global_settings
    
    # 🆕 YENİ: SL/TP aktifleştirildiğinde/kapatıldığında pozisyon monitörünü yönet
    try:
        if global_settings.get("enable_sl_tp", False):
            start_position_price_monitor()
        else:
            stop_position_price_monitor()
    except Exception as e:
        _append_log_txt(f"UYARI: Pozisyon monitörü yönetim hatası: {e}")
        
    # config_to_save'i kaydetmek için _save_config çağrısı orijinal kodda yoktu,
    # ancak config.json'a kaydetme butonunun işlevselliği ayrıdır ve o çalışmaya devam eder.

# ---------------- Streamlit UI ----------------

# ✅ Loading mesajını temizle ve progress'i tamamla
_progress_bar.progress(100, text="✅ Yükleme tamamlandı!")
import time as _time_module
_time_module.sleep(0.3)  # Kullanıcı görsün diye kısa bekle
_loading_placeholder.empty()
_progress_bar.empty()

st.title("Atlas Enterprise AI Algo-Trading Suite")

# ============================================================
# ✅ Autorefresh - Sayfa yenilemesi için
# ============================================================
# Yenileme süresini hesapla
with _global_positions_lock:
    _pos_len = len(_GLOBAL_DATA_STORE.get("positions", {}))

use_websocket_check_refresh = st.session_state.get("use_ws", True)
if not use_websocket_check_refresh:
    _calc_refresh_sec = 4 if _pos_len > 0 else st.session_state.get("refresh_interval_sec", 10)
else:
    _calc_refresh_sec = st.session_state.get("refresh_interval_sec", 10)

# ✅ v93 YENİ: Bar Sync Mode - bar kapandıktan 2 saniye sonra trade yap
bar_sync_mode_refresh = st.session_state.get("bar_sync_mode", False)
if bar_sync_mode_refresh:
    import datetime
    now = datetime.datetime.now()
    current_second = now.second
    
    # Refresh hedefi: Her dakikanın :02'si (bar kapanışından 2sn sonra)
    target_second = 2
    
    if current_second < target_second:
        _calc_refresh_sec = target_second - current_second
    else:
        _calc_refresh_sec = 60 - current_second + target_second
    
    # Debug için sidebar'da göster
    is_active = 2 <= current_second <= 17
    st.sidebar.caption(f"🔄 Bar Sync: {'✅ Aktif' if is_active else f'{_calc_refresh_sec}s → :02'}")

# 2 saniyeden kısa süreleri engelle (Browser'ı dondurur)
if _calc_refresh_sec < 2: 
    _calc_refresh_sec = 2

if _AUTOREFRESH_AVAILABLE:
    st_autorefresh(interval=_calc_refresh_sec * 1000, key="main_refresh_loop")
else:
    st.sidebar.warning("⚠️ streamlit-autorefresh yüklü değil. `pip install streamlit-autorefresh`")
# ============================================================

# ✅ Async DB Writer thread'ini başlat (sadece bir kez)
if "db_writer_started" not in st.session_state:
    _start_db_writer()
    st.session_state["db_writer_started"] = True

# --- WATCHLIST BAŞLATMA (FIX) ---
if "watchlist" not in st.session_state:
    # 1. Önce Global Depo'da veri var mı diye bak (Sayfa yenilendiğinde veriyi korumak için)
    with _global_settings_lock:
        global_watchlist = _GLOBAL_DATA_STORE.get("settings", {}).get("watchlist", [])
    
    if global_watchlist:
        st.session_state["watchlist"] = global_watchlist
    else:
        # 2. Global de boşsa varsayılanları yükle
        default_wl = ["BTCTRY", "ETHUSDT", "SOLUSDT"]
        st.session_state["watchlist"] = default_wl
        
        # 3. Ve hemen Global Depo'yu da güncelle ki Thread'ler görsün!
        with _global_settings_lock:
            if "settings" not in _GLOBAL_DATA_STORE:
                _GLOBAL_DATA_STORE["settings"] = {}
            _GLOBAL_DATA_STORE["settings"]["watchlist"] = default_wl

# --- Sidebar ---
with st.sidebar:
    st.header("Atlas Ayarları")
    exchange = st.selectbox("Borsa Seçimi", ["Binance TR", "Binance Global"], key="exchange", index=["Binance TR", "Binance Global"].index(_INITIAL_CONFIG.get("exchange", "Binance TR")))
    st.subheader("API Anahtarları (Zorunlu)")
    api_key = st.text_input("API Key", type="password", key="api_key_input", value=_INITIAL_CONFIG.get("api_key_input", ""))
    secret  = st.text_input("Secret Key", type="password", key="secret_input", value=_INITIAL_CONFIG.get("secret_input", ""))

    st.subheader("ZigZag Ayarları")
    interval_map = {"1dk":"1m","5dk":"5m","15dk":"15m","1s":"1h","4s":"4h"}
    interval_keys = list(interval_map.keys())
    int_default = st.session_state.get("interval_select", "5dk")
    interval = st.selectbox("Bar Aralığı", interval_keys, index=interval_keys.index(int_default), key="interval_select",
                           help="⚠️ ETKİLEDİĞİ FİLTRELER: MTF Trend, SMC, Regime, ZigZag, Smart Exit, XGBoost AI. Score Engine skoru ETKİLENMEZ (sabit 15m+1h+4h).")
    int_str = interval_map[interval]
    st.caption("📊 **Bar Aralığı Etkisi:** MTF→üst TF belirler | SMC/Regime/Smart Exit→bu TF verisini kullanır | Backtest uyumu için: MTF/SMC kapalı veya 1sa seçin")
    depth = st.slider("Depth (Trend uzunluğu)", 5, 50, 15, key="depth", help="ZigZag trend uzunluğu. ⚠️ Bar Aralığı verisini kullanır!")
    deviation = st.slider("Deviation (%) (Sapma)", 0.5, 5.0, 1.2, 0.1, key="deviation", help="ZigZag sapma yüzdesi. ⚠️ Bar Aralığı verisini kullanır!")
    backstep = st.slider("Backstep (Pivot güncelleme)", 1, 15, 2, key="backstep", help="ZigZag pivot güncelleme. ⚠️ Bar Aralığı verisini kullanır!")

    st.subheader("AI ve Alarm Ayarları")
    
    # ✅ v53: Skor Motoru her zaman kullanılabilir (XGBoost gerektirmez)
    use_ai_default = _INITIAL_CONFIG.get("use_ai", True)
    use_ai = st.checkbox("Sinyal motorunu kullan", use_ai_default, key="use_ai")
    
    if use_ai:
        ai_mode_default = _INITIAL_CONFIG.get("ai_mode", "Score Engine (MTF)")
        ai_mode_options = ["Score Engine (MTF)", "AI-only (XGBoost)", "ZigZag + AI onay"]
        
        # Default index bul
        try:
            ai_mode_idx = ai_mode_options.index(ai_mode_default)
        except:
            ai_mode_idx = 0  # Score Engine default
        
        ai_mode = st.radio("Sinyal modu", ai_mode_options, index=ai_mode_idx, key="ai_mode",
                          help="Score Engine: EMA+BOLL+RSI+Hacim+DMI/ADX tabanlı MTF skor motoru (XGBoost gerektirmez, Bar Aralığından ETKİLENMEZ). AI-only/ZigZag: ⚠️ Bar Aralığı verisini kullanır!")
        
        # ═══════════════════════════════════════════════════════════
        # Score Engine Ayarları
        # ═══════════════════════════════════════════════════════════
        if ai_mode == "Score Engine (MTF)":
            st.markdown("---")
            st.markdown("**📊 Skor Motoru Ayarları (EMA + BOLL + RSI + Hacim + DMI/ADX)**")
            
            # ✅ v93 YENİ: Bar Senkronizasyon Modu
            col_sync, col_open, col_rsi = st.columns(3)
            with col_sync:
                bar_sync_mode = st.checkbox(
                    "🔄 Bar Sync Mode",
                    value=_INITIAL_CONFIG.get("bar_sync_mode", False),
                    key="bar_sync_mode",
                    help="AÇIK: Backtest uyumlu - dakika başında kontrol, kapanmış bar verisi kullanılır.\\nKAPALI: Gerçek zamanlı - anlık veri kullanılır."
                )
            with col_open:
                # ✅ v17: _INITIAL_CONFIG'den yükle
                include_open_candle = st.checkbox(
                    "Açık Mumu Dahil Et (Canlı RSI)", 
                    value=_INITIAL_CONFIG.get("include_open_candle", True),
                    key="include_open_candle",
                    help="AÇIK: RSI ve skorlar son (hareketli) muma göre hesaplanır.\nKAPALI: Sadece kapanmış mumlar kullanılır."
                )
            with col_rsi:
                # ✅ v17: _INITIAL_CONFIG'den yükle
                rsi_method_default = _INITIAL_CONFIG.get("rsi_method", "sma")
                rsi_method_options = ["wilder", "ema", "sma"]
                rsi_method_idx = rsi_method_options.index(rsi_method_default) if rsi_method_default in rsi_method_options else 2
                rsi_method = st.selectbox(
                    "📈 RSI Hesaplama Yöntemi",
                    rsi_method_options,
                    index=rsi_method_idx,
                    key="rsi_method",
                    help="wilder: TradingView/Pro uyumlu (RMA), ema: Span tabanlı, sma: Basit ortalama (Paribu uyumlu)"
                )
            
            # Eşik ayarları - v53 güncellenmiş değerler
            col_thr1, col_thr2 = st.columns(2)
            with col_thr1:
                score_enter = st.slider("🟢 ENTER Eşiği", 0, 90, 
                                       int(_INITIAL_CONFIG.get("score_enter", 60)), 1,
                                       key="score_enter",
                                       help="Skor bu değerin üstündeyse AL sinyali")
            with col_thr2:
                score_exit = st.slider("🔴 EXIT Eşiği", 0, 90,   # ✅ v8 FIX: max 55 → 70 → 90
                                      int(_INITIAL_CONFIG.get("score_exit", 60)), 1,
                                      key="score_exit",
                                      help="Skor bu değerin altına düşerse SAT sinyali")
            
            col_thr3, col_thr4 = st.columns(2)
            with col_thr3:
                score_hold = st.slider("🟡 HOLD Floor", 0, 90, 
                                      int(_INITIAL_CONFIG.get("score_hold", 55)), 1,
                                      key="score_hold",
                                      help="Skor bu değerin üstündeyse pozisyon tutulur")
            with col_thr4:
                score_panic = st.slider("⚠️ PANIC Eşiği", 0, 90, 
                                       int(_INITIAL_CONFIG.get("score_panic", 25)), 1,
                                       key="score_panic",
                                       help="Skor bu değerin altına düşerse acil çıkış")
            
            # TF ağırlıkları (gelişmiş ayarlar)
            with st.expander("⚙️ Gelişmiş: TF Ağırlıkları"):
                st.markdown("Zaman dilimi ağırlıkları (toplam 1.0 olmalı)")
                col_w1, col_w2, col_w3 = st.columns(3)
                with col_w1:
                    # ✅ v17: _INITIAL_CONFIG'den yükle
                    w_4h = st.slider("4h Ağırlık", 0.0, 0.90, float(_INITIAL_CONFIG.get("score_w_4h", 0.35)), 0.01, key="score_w_4h")
                with col_w2:
                    w_1h = st.slider("1h Ağırlık", 0.0, 0.90, float(_INITIAL_CONFIG.get("score_w_1h", 0.35)), 0.01, key="score_w_1h")
                with col_w3:
                    w_15m = st.slider("15m Ağırlık", 0.0, 0.90, float(_INITIAL_CONFIG.get("score_w_15m", 0.30)), 0.01, key="score_w_15m")
                
                # Toplam kontrolü
                total_w = w_4h + w_1h + w_15m
                if abs(total_w - 1.0) > 0.01:
                    st.warning(f"⚠️ Toplam ağırlık: {total_w:.2f} (1.0 olmalı)")
                
                # v16: ENTER/EXIT RSI Koşulları
                st.markdown("---")
                st.markdown("**📊 ENTER/EXIT RSI Koşulları**")
                
                col_rsi1, col_rsi2 = st.columns(2)
                with col_rsi1:
                    st.markdown("🟢 **ENTER Koşulları**")
                    # ✅ v29: RSI 15m Min eklendi
                    enter_rsi_15m_min = st.slider(
                        "RSI 15m Min", 30, 90, int(_INITIAL_CONFIG.get("enter_rsi_15m_min", 35)), 5,  # ✅ BACKTEST UYUMLU: 35
                        key="enter_rsi_15m_min",
                        help="ENTER için RSI 15m bu değerin üstünde olmalı"
                    )
                    # ✅ v53.52 YENİ: ENTER için RSI 15m Max - aşırı alımda giriş engelle
                    enter_rsi_15m_max = st.slider(
                        "RSI 15m Max", 50, 99, int(_INITIAL_CONFIG.get("enter_rsi_15m_max", 95)), 1,  # ✅ BACKTEST UYUMLU: 95
                        key="enter_rsi_15m_max",
                        help="⚠️ ENTER için RSI 15m bu değerin ALTINDA olmalı (aşırı alımda giriş engelle)"
                    )
                    enter_rsi_1h_min = st.slider(
                        "RSI 1h Min", 30, 90, int(_INITIAL_CONFIG.get("enter_rsi_1h_min", 65)), 5,
                        key="enter_rsi_1h_min",
                        help="ENTER için RSI 1h bu değerin üstünde olmalı"
                    )
                    enter_rsi_4h_min = st.slider(
                        "RSI 4h Min", 30, 90, int(_INITIAL_CONFIG.get("enter_rsi_4h_min", 35)), 5,  # ✅ BACKTEST UYUMLU: 35
                        key="enter_rsi_4h_min",
                        help="ENTER için RSI 4h bu değerin üstünde olmalı"
                    )
                
                with col_rsi2:
                    st.markdown("🔴 **EXIT Koşulları**")
                    # ✅ v29: RSI 15m Max eklendi
                    exit_rsi_15m_max = st.slider(
                        "RSI 15m Max", 30, 90, int(_INITIAL_CONFIG.get("exit_rsi_15m_max", 75)), 5,
                        key="exit_rsi_15m_max",
                        help="EXIT için RSI 15m bu değerin altında olmalı"
                    )
                    exit_rsi_1h_max = st.slider(
                        "RSI 1h Max", 30, 90, int(_INITIAL_CONFIG.get("exit_rsi_1h_max", 65)), 5,
                        key="exit_rsi_1h_max",
                        help="EXIT için RSI 1h bu değerin altında olmalı"
                    )
                
                st.caption(f"ENTER: Skor≥{st.session_state.get('score_enter', 60)} + RSI_15m∈[{enter_rsi_15m_min},{st.session_state.get('enter_rsi_15m_max', 85)}] + RSI_1h≥{enter_rsi_1h_min} + RSI_4h≥{enter_rsi_4h_min}")
                st.caption(f"EXIT: Skor≤{st.session_state.get('score_exit', 60)} + RSI_15m<{exit_rsi_15m_max} + RSI_1h<{exit_rsi_1h_max}")
                
                # ✅ v27: Momentum Filter Toggle
                # ✅ v53.48: 15m+1h kombinasyonu, eşik -0.5
                st.markdown("---")
                st.markdown("**🔄 v53.48 Momentum Filter**")
                momentum_filter_enabled = st.checkbox(
                    "Momentum Filter Aktif",
                    value=_INITIAL_CONFIG.get("momentum_filter_enabled", True),  # ✅ v75 OPTİMİZE: AÇIK
                    key="momentum_filter_enabled",
                    help="ON: 15m+1h momentum ≤-0.5 ise ENTER engellenir. OFF: Filter devre dışı."
                )
                if not momentum_filter_enabled:
                    st.caption("⚠️ Momentum filter KAPALI")
                else:
                    st.caption("✅ Momentum filter AÇIK (v75 Optimize)")  # ✅ v75: AÇIK optimal
                
                # ✅ v45 NEW: RSI Divergence (Leading Gösterge)
                st.markdown("---")
                st.markdown("**📉 v45 RSI Divergence (Öncü Gösterge)**")
                divergence_enabled = st.checkbox(
                    "RSI Divergence Aktif",
                    value=_INITIAL_CONFIG.get("divergence_enabled", True),
                    key="divergence_enabled",
                    help="ON: Bearish divergence tespit edilirse ENTER engellenir. Bullish divergence bilgi amaçlıdır."
                )
                if divergence_enabled:
                    div_col1, div_col2 = st.columns(2)
                    with div_col1:
                        divergence_lookback = st.slider(
                            "Lookback (bar)",
                            min_value=5, max_value=20, 
                            value=_INITIAL_CONFIG.get("divergence_lookback", 20),
                            key="divergence_lookback",
                            help="Divergence tespiti için geriye bakılacak bar sayısı"
                        )
                    with div_col2:
                        divergence_threshold = st.slider(
                            "Min Güç (%)",
                            min_value=10, max_value=50,
                            value=_INITIAL_CONFIG.get("divergence_threshold", 20),
                            key="divergence_threshold",
                            help="Bu güçten düşük divergence'lar göz ardı edilir"
                        )
                    st.caption("📉 Bearish Div: Fiyat↑ RSI↓ = ENTER engelle | 📈 Bullish Div: Fiyat↓ RSI↑ = bilgi")
                else:
                    st.caption("⚠️ RSI Divergence KAPALI")
                
                # ✅ v45 NEW: Volume Spike (Leading Gösterge)
                st.markdown("---")
                st.markdown("**📊 v45 Volume Spike (Öncü Gösterge)**")
                volume_spike_enabled = st.checkbox(
                    "Volume Spike Aktif",
                    value=_INITIAL_CONFIG.get("volume_spike_enabled", True),
                    key="volume_spike_enabled",
                    help="ON: Satış baskısı tespit edilirse ENTER engellenir. Alış baskısı bilgi amaçlıdır."
                )
                if volume_spike_enabled:
                    vs_col1, vs_col2 = st.columns(2)
                    with vs_col1:
                        volume_spike_threshold = st.slider(
                            "Spike Eşiği (x)",
                            min_value=1.0, max_value=4.0, step=0.1,
                            value=_INITIAL_CONFIG.get("volume_spike_threshold", 1.0),
                            key="volume_spike_threshold",
                            help="Ortalama hacmin kaç katı spike sayılır (1.0 = ortalama, 2.0 = 2x)"
                        )
                    with vs_col2:
                        volume_spike_lookback = st.slider(
                            "Lookback (bar)",
                            min_value=10, max_value=50,
                            value=_INITIAL_CONFIG.get("volume_spike_lookback", 20),
                            key="volume_spike_lookback",
                            help="Ortalama hacim hesaplaması için bar sayısı"
                        )
                    st.caption("🔴 Satış Baskısı: Spike + Kırmızı = ENTER engelle | 🟢 Alış Baskısı: Spike + Yeşil = bilgi")
                else:
                    st.caption("⚠️ Volume Spike KAPALI")
                
                # ✅ v45 NEW: Short-Term Momentum (Leading Gösterge)
                st.markdown("---")
                st.markdown("**📈 v45 Kısa Vadeli Momentum (Öncü Gösterge)**")
                stm_enabled = st.checkbox(
                    "Kısa Vadeli Momentum Aktif",
                    value=_INITIAL_CONFIG.get("stm_enabled", True),
                    key="stm_enabled",
                    help="ON: Güçlü düşüş tespit edilirse ENTER engellenir. Güçlü yükseliş bilgi amaçlıdır."
                )
                if stm_enabled:
                    stm_col1, stm_col2 = st.columns(2)
                    with stm_col1:
                        stm_lookback = st.slider(
                            "Lookback (bar)",
                            min_value=3, max_value=10,
                            value=_INITIAL_CONFIG.get("stm_lookback", 7),
                            key="stm_lookback",
                            help="Son kaç bar'a bakılacak (3-5 önerilir)"
                        )
                    with stm_col2:
                        stm_threshold = st.slider(
                            "Düşüş Eşiği (%)",
                            min_value=1.0, max_value=5.0, step=0.5,
                            value=_INITIAL_CONFIG.get("stm_threshold", 1.0),
                            key="stm_threshold",
                            help="Bu eşiğin altında düşüş varsa ENTER engellenir"
                        )
                    st.caption(f"📉 Düşüş ≤-{stm_threshold}% = ENTER engelle | 🚀 Yükseliş ≥+3% = bilgi")
                else:
                    st.caption("⚠️ Kısa Vadeli Momentum KAPALI")
                
                # ✅ v45 NEW: Candle Patterns (Leading Gösterge)
                st.markdown("---")
                st.markdown("**🕯️ v74 Mum Formasyonları (Gold Standard)**")
                candle_enabled = st.checkbox(
                    "Mum Formasyonları Aktif",
                    value=_INITIAL_CONFIG.get("candle_enabled", True),
                    key="candle_enabled",
                    help="ON: Bearish pattern tespit edilirse ENTER engellenir."
                )
                if candle_enabled:
                    # ✅ v74 YENİ: Candle Version Seçimi
                    candle_version = st.selectbox(
                        "Candle Version",
                        options=[1, 2],
                        index=1,  # Default: v2
                        key="candle_version",
                        format_func=lambda x: {
                            1: "v1 - Basic (2 pattern)",
                            2: "v2 - Gold Standard (9 pattern) ⭐"
                        }.get(x, str(x)),
                        help="v2: 9 pattern, tier sistemi, volume confirmation"
                    )
                    
                    if candle_version == 2:
                        col_tier, col_str = st.columns(2)
                        with col_tier:
                            candle_min_tier = st.selectbox(
                                "Min Tier",
                                options=[1, 2, 3],
                                index=2,  # Default: 3
                                key="candle_min_tier",
                                format_func=lambda x: {
                                    1: "Tier 1 (En Güçlü)",
                                    2: "Tier 2 (Güçlü)",
                                    3: "Tier 3 (Uyarı)"
                                }.get(x, str(x)),
                                help="Pattern tier ≤ seçilen tier ise BLOCK"
                            )
                        with col_str:
                            candle_min_strength = st.slider(
                                "Min Strength",
                                min_value=0.1,
                                max_value=1.0,
                                value=_INITIAL_CONFIG.get("candle_min_strength", 0.5),
                                step=0.1,
                                key="candle_min_strength",
                                help="Pattern strength ≥ bu değer ise BLOCK"
                            )
                        
                        st.caption(f"🎯 Tier≤{candle_min_tier}, Strength≥{candle_min_strength:.1f} → BLOCK")
                        st.caption("📊 TIER 1: Evening Star, Three Black Crows")
                        st.caption("📊 TIER 2: Bearish Engulfing, Dark Cloud, Gravestone")
                        st.caption("📊 TIER 3: Shooting Star, Hanging Man, Harami, Doji")
                    else:
                        st.caption("⭐ Shooting Star / 🔴 Bearish Engulfing = ENTER engelle")
                        st.caption("🔨 Hammer / 🟢 Bullish Engulfing = bilgi")
                else:
                    st.caption("⚠️ Mum Formasyonları KAPALI")
                
                # ✅ v45 NEW: Shadow Trading
                st.markdown("---")
                st.markdown("**🔮 v45 Shadow Trading**")
                shadow_enabled = st.checkbox(
                    "Shadow Trading Aktif",
                    value=_INITIAL_CONFIG.get("shadow_trading_enabled", True),
                    key="shadow_trading_enabled",
                    help="Block olan trade'lerin 'eğer girseydik' simülasyonunu kaydet"
                )
                if shadow_enabled:
                    st.caption("📝 Block olunca hayali trade kaydedilir")
                    
                    # ✅ v53.47 YENİ: EXIT Block Modu
                    exit_block_mode = st.selectbox(
                        "EXIT Block Modu",
                        options=["log", "block", "off"],
                        index=0,  # Varsayılan: log
                        key="exit_block_mode",
                        format_func=lambda x: {
                            "log": "📝 Sadece Log (Veri Topla)",
                            "block": "🚫 Aktif (EXIT Engelle)",
                            "off": "❌ Kapalı"
                        }.get(x, x),
                        help="Bullish sinyal varken EXIT'i engelle veya sadece log tut"
                    )
                    if exit_block_mode == "log":
                        st.caption("🔬 EXIT anında bullish sinyaller loglanıyor")
                    elif exit_block_mode == "block":
                        st.caption("⚠️ Bullish sinyal = EXIT engellenir")
                    
                    # Butonlar yan yana
                    shadow_col1, shadow_col2 = st.columns(2)
                    
                    with shadow_col1:
                        # Analiz butonu
                        if st.button("📊 Analiz", key="show_shadow_report"):
                            try:
                                report = get_shadow_trading_report()
                                
                                st.markdown("---")
                                st.markdown(f"**Toplam:** {report['total']} | **Açık:** {report['open']}")
                                st.markdown(f"**Genel Doğruluk:** {report['overall_accuracy']:.0%}")
                                
                                if report["by_block_type"]:
                                    st.markdown("**Block Tipi:**")
                                    for block_type, data in report["by_block_type"].items():
                                        acc_color = "🟢" if data["accuracy"] >= 0.65 else "🟡" if data["accuracy"] >= 0.50 else "🔴"
                                        st.caption(f"{acc_color} {block_type}: W:{data['winner']} L:{data['loser']} → {data['accuracy']:.0%}")
                                else:
                                    st.caption("Henüz kapalı trade yok")
                            except Exception as e:
                                st.caption(f"Hata: {e}")
                    
                    with shadow_col2:
                        # Güncelleme butonu
                        if st.button("🔄 Güncelle", key="update_shadow_trades"):
                            try:
                                # ✅ v53.50 FIX: Fiyatları _GLOBAL_DATA_STORE'dan al (monitor thread ile aynı kaynak)
                                current_prices = {}
                                
                                # 1. Önce WS verilerinden dene
                                try:
                                    with _global_ws_data_lock:
                                        for sym, ws_data in _GLOBAL_DATA_STORE.get("ws_data", {}).items():
                                            if ws_data and "live_price" in ws_data and ws_data["live_price"] > 0:
                                                current_prices[sym] = ws_data["live_price"]
                                except:
                                    pass
                                
                                # 2. WS yoksa session_state'ten dene (fallback)
                                if not current_prices:
                                    for sym in st.session_state.get("selected_symbols", []):
                                        price = st.session_state.get(f"live_price_{sym}", 0)
                                        if price > 0:
                                            current_prices[sym] = price
                                
                                # 3. Hala yoksa Binance API'den çek
                                if not current_prices:
                                    try:
                                        import requests
                                        # Shadow trades'deki sembolleri al
                                        conn = sqlite3.connect("atlas_trades.db")
                                        cursor = conn.cursor()
                                        cursor.execute("SELECT DISTINCT symbol FROM shadow_trades WHERE status = 'OPEN'")
                                        shadow_symbols = [row[0] for row in cursor.fetchall()]
                                        conn.close()
                                        
                                        for sym in shadow_symbols:
                                            try:
                                                resp = requests.get(f"https://api.binance.com/api/v3/ticker/price?symbol={sym}", timeout=5)
                                                if resp.status_code == 200:
                                                    data = resp.json()
                                                    current_prices[sym] = float(data["price"])
                                            except:
                                                pass
                                    except:
                                        pass
                                
                                if current_prices:
                                    update_shadow_trades(current_prices)
                                    st.success(f"✅ {len(current_prices)} coin güncellendi")
                                    st.rerun()
                                else:
                                    st.warning("Fiyat verisi yok - WS bağlantısını kontrol edin")
                            except Exception as e:
                                st.error(f"Hata: {e}")
                else:
                    st.caption("⚠️ Shadow Trading KAPALI")
                
                # ✅ v27: Minimum Bar Koşulları
                st.markdown("---")
                st.markdown("**📊 Minimum Bar Koşulları**")
                min_bars_options = ["Standart (50/50/50)", "Erken Başlangıç (30/20/10)", "Backtest Uyumlu (20/20/20)"]
                min_bars_default = _INITIAL_CONFIG.get("min_bars_mode", "Standart (50/50/50)")
                min_bars_index = min_bars_options.index(min_bars_default) if min_bars_default in min_bars_options else 0
                min_bars_mode = st.radio(
                    "Mod",
                    min_bars_options,
                    index=min_bars_index,
                    key="min_bars_mode",
                    help="Standart: Her TF için min 50 bar. Erken Başlangıç: 15m≥30, 1h≥20, 4h≥10. Backtest Uyumlu: Her TF için 20 bar (backtest ile aynı)"
                )
                if min_bars_mode == "Erken Başlangıç (30/20/10)":
                    st.caption("⚡ Erken başlangıç - göstergeler daha az veri ile hesaplanır")
                elif min_bars_mode == "Backtest Uyumlu (20/20/20)":
                    st.caption("🔬 Backtest ile aynı min_bars değerleri - sonuçlar tutarlı olur")
            
            # Score Engine modunda XGBoost değişkenleri için varsayılan değerler
            # (session_state'e yazılarak diğer kodların çalışmasını sağlar)
            if "ai_train_mode" not in st.session_state:
                st.session_state["ai_train_mode"] = "Riskli (300 Bar)"
            if "ai_train_bars" not in st.session_state:
                st.session_state["ai_train_bars"] = 8000
            if "ai_thr_mode" not in st.session_state:
                st.session_state["ai_thr_mode"] = "Otomatik (ADX/EMA/ATR)"
        
        # ═══════════════════════════════════════════════════════════════════════
        # XGBoost tabanlı modlar (AI-only veya ZigZag+AI)
        # ═══════════════════════════════════════════════════════════════════════
        elif ai_mode in ["AI-only (XGBoost)", "ZigZag + AI onay"]:
            # XGBoost uyarısı
            if XGBClassifier is None:
                st.warning("⚠️ XGBoost kütüphanesi yüklü değil! Bu mod çalışmayacak. Yüklemek için: `pip install xgboost`")
            
            ai_train_mode_default = _INITIAL_CONFIG.get("ai_train_mode", "Riskli (300 Bar)")
            ai_train_mode = st.radio(
                "AI Eğitim Modu (Min Bar)", 
                ["Yüksek Risk (120 Bar)", "Riskli (300 Bar)", "Normal (600 Bar)", "Güvenli (1200 Bar)"], 
                key="ai_train_mode", 
                index=["Yüksek Risk (120 Bar)", "Riskli (300 Bar)", "Normal (600 Bar)", "Güvenli (1200 Bar)"].index(ai_train_mode_default),
                help="AI'nin sinyal üretmesi için gereken *minimum* temiz bar sayısını belirler."
            )
            
            ai_thr_mode_default = _INITIAL_CONFIG.get("ai_thr_mode", "Otomatik (ADX/EMA/ATR)")
            ai_thr_mode = st.selectbox(
                "AI Eşik Modu",
                ["Otomatik (ADX/EMA/ATR)", "Manuel (slaytlarla)"],
                index=0 if str(ai_thr_mode_default).startswith("Otomatik") else 1,
                key="ai_thr_mode",
                help="Otomatik: Bar aralığı ve rejime göre optimize edilmiş threshold'lar kullanılır."
            )
            
            if str(ai_thr_mode).startswith("Manuel"):
                ai_buy_thr  = st.slider("AI BUY eşiği (p_up ≥)", 0.50, 0.95, float(_INITIAL_CONFIG.get("ai_buy_thr", 0.80)), 0.01, key="ai_buy_thr")
                ai_sell_thr = st.slider("AI SELL eşiği (p_up ≤)", 0.10, 0.90, float(_INITIAL_CONFIG.get("ai_sell_thr", 0.70)), 0.01, key="ai_sell_thr")
            
            # Intrabar AI
            ai_intrabar_default = _INITIAL_CONFIG.get("ai_intrabar", False)
            ai_intrabar = st.checkbox(
                "Intrabar AI (Açık bar dahil)", 
                ai_intrabar_default, 
                key="ai_intrabar",
                help="OFF: p_up sadece kapanmış barlara göre hesaplanır. ON: Açık bar da dahil edilir."
            )
        
        # ═══════════════════════════════════════════════════════════════════════
        # Ortak Ayarlar (Tüm modlar için)
        # ═══════════════════════════════════════════════════════════════════════
        st.markdown("---")
        
        # Regime Filter
        regime_filter_default = _INITIAL_CONFIG.get("regime_filter", False)
        regime_filter = st.checkbox(
            "🐻 BEAR Rejimde BUY Engelle",
            regime_filter_default,
            key="regime_filter",
            help="Açık: BEAR rejimde BUY engellenir, BULL ve RANGE'de işlem yapılır. ⚠️ Bar Aralığı verisini kullanır!"
        )
        
        # ADX Threshold
        adx_threshold_default = _INITIAL_CONFIG.get("adx_threshold", 25)
        adx_threshold = st.slider(
            "📊 ADX Eşik Değeri",
            15, 50, adx_threshold_default, 1,
            key="adx_threshold",
            help="ADX bu değerin üstündeyse trend var sayılır. ⚠️ Bar Aralığı verisini kullanır!"
        )
        
        # ✅ v32 YENİ: Düşük ADX'te BUY Engelle
        low_adx_block_default = _INITIAL_CONFIG.get("low_adx_block", False)
        low_adx_block = st.checkbox(
            "📉 Düşük ADX'te BUY Engelle",
            low_adx_block_default,
            key="low_adx_block",
            help="Açık: ADX eşik değerinin altındaysa BUY sinyali engellenir (trend zayıf, rejim ne olursa olsun). ⚠️ Bar Aralığı verisini kullanır!"
        )
        
        # ✅ v36 YENİ: MACD Rising Filtresi
        macd_rising_filter_default = _INITIAL_CONFIG.get("macd_rising_filter", True)  # ✅ v76.1: default AÇIK
        macd_rising_filter = st.checkbox(
            "📊 MACD Rising Filtresi",
            macd_rising_filter_default,
            key="macd_rising_filter",
            help="Açık: MACD Histogram > 0 VE önceki bardan yükseliyor olmalı. AVAX'ta +8% WR, MEME'de +4% WR iyileşmesi."
        )
        
        # MTF Filter
        mtf_filter_default = _INITIAL_CONFIG.get("mtf_filter", False)
        mtf_filter = st.checkbox(
            "📈 MTF Trend Filtresi",
            mtf_filter_default,
            key="mtf_filter",
            help="Sinyal sadece üst zaman dilimi trendi ile uyumluysa geçerli. ⚠️ Bar Aralığına göre üst TF belirlenir: 1dk/5dk→1h, 15dk→4h, 1s→1d"
        )
        
        # MTF EMA Period
        if mtf_filter:
            mtf_ema_default = _INITIAL_CONFIG.get("mtf_ema_period", 200)
            mtf_ema_period = st.selectbox(
                "MTF EMA Periyodu",
                [50, 100, 200],
                index=[50, 100, 200].index(mtf_ema_default) if mtf_ema_default in [50, 100, 200] else 2,
                key="mtf_ema_period",
                help="Üst zaman diliminde trend belirlemek için EMA periyodu. 200=kurumsal standart (önerilen), 50=hızlı tepki"
            )
        
        # ✅ v12.1 YENİ: SMC (Smart Money Concepts) Filtresi
        smc_filter_default = _INITIAL_CONFIG.get("smc_filter", False)
        smc_filter = st.checkbox(
            "🧠 SMC Filtresi (Order Blocks / BOS / Sweeps)",
            smc_filter_default,
            key="smc_filter",
            help="Açık: Sinyal sadece kurumsal bölgelerle (Order Block) veya yapı kırılımları (BOS) ile uyumluysa geçerli. ⚠️ Bar Aralığı verisini kullanır! Backtest 1h kullanır."
        )
        
        if smc_filter:
            smc_min_strength_default = _INITIAL_CONFIG.get("smc_min_strength", 1)
            smc_min_strength = st.slider(
                "SMC Min. Güç (1-3)",
                1, 3, smc_min_strength_default,
                key="smc_min_strength",
                help="Kaç SMC konsepti uyuşmalı? 1=tek sinyal yeter, 2=iki sinyal (önerilen), 3=hepsi"
            )
            
            # ✅ v28 YENİ: SMC EXIT Filtresi (ENTRY'den bağımsız)
            smc_exit_filter_default = _INITIAL_CONFIG.get("smc_exit_filter", 0)
            smc_exit_filter = st.selectbox(
                "🚪 SMC EXIT Filtresi",
                ["0 - Kapalı (EXIT'e karışma)", "1 - SMC SELL onayı gerekli", "2 - Güçlü SMC SELL gerekli (strength≥2)"],
                index=smc_exit_filter_default,
                key="smc_exit_filter",
                help="EXIT sinyalleri için ayrı SMC kontrolü. 0=Kapalı (mevcut), 1=SMC SELL onayı, 2=Güçlü SELL"
            )
            if smc_exit_filter != "0 - Kapalı (EXIT'e karışma)":
                st.caption("⚠️ Dikkat: SMC Exit açıkken, kârlı pozisyonlardan çıkış engellenebilir!")
            
            st.caption("📊 SMC: OB=Order Block, BOS=Break of Structure, Sweep=Likidite Avı")
        
        # ✅ v12.1 YENİ: Market Sentiment Filtresi (Funding/OI/Orderbook)
        sentiment_filter_default = _INITIAL_CONFIG.get("sentiment_filter", False)
        sentiment_filter = st.checkbox(
            "📈 Market Sentiment Filtresi (Funding/OI/Orderbook)",
            sentiment_filter_default,
            key="sentiment_filter",
            help="Açık: Sinyal sadece piyasa sentiment'ı ters yönde değilse geçerli. Funding Rate + Open Interest + Orderbook analizi."
        )
        
        if sentiment_filter:
            st.caption("📊 Sentiment: Funding (Futures) + OI Trend + Orderbook Depth birleşik analizi")
        
        # ═══════════════════════════════════════════════════════════════════════
        # ✅ v31 YENİ: CONFLUENCE SCORING SİSTEMİ
        # ═══════════════════════════════════════════════════════════════════════
        st.markdown("---")
        st.markdown("##### 🎯 Confluence Scoring (Akıllı Sinyal Puanlama)")
        
        # ✅ v53: Score Engine modunda Confluence otomatik kapalı
        if ai_mode == "Score Engine (MTF)":
            st.info("ℹ️ Score Engine (MTF) modunda Confluence Scoring otomatik kapalıdır. Score Engine kendi MTF tabanlı skorlama sistemini kullanır.")
            confluence_enabled = False
        else:
            confluence_enabled_default = _INITIAL_CONFIG.get("confluence_enabled", True)
            confluence_enabled = st.checkbox(
                "🎯 Confluence Scoring Aktif",
                confluence_enabled_default,
                key="confluence_enabled",
                help="Açık: Filtreler şelale (hepsi geçmeli) yerine puanlama sistemi kullanır. Daha fazla işlem fırsatı!"
            )
            
            if confluence_enabled:
                col_conf1, col_conf2 = st.columns(2)
                with col_conf1:
                    min_buy_score_default = _INITIAL_CONFIG.get("min_buy_score", 70)  # v52 GOLD: 50→70
                    min_buy_score = st.slider(
                        "🟢 Min BUY Skoru",
                        30, 90, min_buy_score_default, 5,
                        key="min_buy_score",
                        help="BUY sinyali için minimum puan. Düşük=daha çok işlem, Yüksek=daha seçici"
                    )
                with col_conf2:
                    min_sell_score_default = _INITIAL_CONFIG.get("min_sell_score", 50)
                    min_sell_score = st.slider(
                        "🔴 Min SELL Skoru",
                        30, 90, min_sell_score_default, 5,
                        key="min_sell_score",
                        help="SELL sinyali için minimum puan."
                    )
                
                # ✅ v95.4: Gelişmiş Skor Ayarları (eskiden hardcoded)
                with st.expander("⚙️ Gelişmiş Skor Ayarları", expanded=False):
                    st.caption("⚠️ Bu ayarlar eskiden kodda sabit (hardcoded) idi. Dikkatli değiştirin!")
                    
                    col_adv1, col_adv2 = st.columns(2)
                    with col_adv1:
                        entry_offset_default = _INITIAL_CONFIG.get("entry_offset", 10)
                        entry_offset = st.slider(
                            "📈 ENTRY Offset",
                            0, 30, entry_offset_default, 1,
                            key="entry_offset",
                            help="ENTRY eşiği = Min Score + Offset. Örn: Min=70, Offset=10 → ENTRY≥80"
                        )
                        
                        strong_entry_default = _INITIAL_CONFIG.get("strong_entry_threshold", 90)
                        strong_entry_threshold = st.slider(
                            "💪 STRONG ENTRY Eşiği",
                            70, 100, strong_entry_default, 1,
                            key="strong_entry_threshold",
                            help="Bu skorun üstünde STRONG_ENTRY sinyali üretilir"
                        )
                    
                    with col_adv2:
                        weak_offset_default = _INITIAL_CONFIG.get("weak_offset", 15)
                        weak_offset = st.slider(
                            "📉 WEAK Gösterim Offset",
                            5, 30, weak_offset_default, 1,
                            key="weak_offset",
                            help="UI'de WEAK gösterimi = Exit Eşik - Offset"
                        )
                        
                        near_miss_distance_default = _INITIAL_CONFIG.get("near_miss_distance", 5)
                        near_miss_distance = st.slider(
                            "🎯 Near Miss Mesafesi",
                            1, 15, near_miss_distance_default, 1,
                            key="near_miss_distance",
                            help="ENTER eşiğine bu kadar yaklaşınca near miss logu yazılır"
                        )
                    
                    st.markdown("##### 📊 Pozisyon Boyutu Çarpanları (Size Multiplier)")
                    col_sz1, col_sz2, col_sz3 = st.columns(3)
                    with col_sz1:
                        size_mult_strong_default = _INITIAL_CONFIG.get("size_mult_strong", 1.5)
                        size_mult_strong = st.number_input(
                            "STRONG",
                            0.1, 3.0, size_mult_strong_default, 0.1,
                            key="size_mult_strong",
                            help="STRONG_ENTRY için pozisyon çarpanı"
                        )
                    with col_sz2:
                        size_mult_entry_default = _INITIAL_CONFIG.get("size_mult_entry", 1.0)
                        size_mult_entry = st.number_input(
                            "ENTRY",
                            0.1, 3.0, size_mult_entry_default, 0.1,
                            key="size_mult_entry",
                            help="ENTRY için pozisyon çarpanı"
                        )
                    with col_sz3:
                        size_mult_weak_default = _INITIAL_CONFIG.get("size_mult_weak", 0.7)
                        size_mult_weak = st.number_input(
                            "WEAK",
                            0.1, 3.0, size_mult_weak_default, 0.1,
                            key="size_mult_weak",
                            help="WEAK_ENTRY için pozisyon çarpanı"
                        )
                    
                    st.caption(f"📌 Hesaplanan Eşikler: ENTRY≥{min_buy_score + entry_offset}, STRONG≥{strong_entry_threshold}, WEAK aralığı: [{min_buy_score}, {min_buy_score + entry_offset})")
                
                st.caption(f"""
                📊 **Puanlama (5m GOLD):** AI (50) + SMC (25) + Regime (20) + Sentiment (5) = 100
                • MTF = VETO (geçmezse işlem yok)
                • ≥{strong_entry_threshold}: Güçlü Giriş ({size_mult_strong}x) | ≥{min_buy_score + entry_offset}: Normal ({size_mult_entry}x) | ≥{min_buy_score}: Zayıf ({size_mult_weak}x)
                """)
        
        st.markdown("---")
        
        # ✅ v4: Train bars - Sadece XGBoost modlarında göster
        # Score Engine modu XGBoost kullanmıyor
        ai_thr_mode = st.session_state.get("ai_thr_mode", "Otomatik (ADX/EMA/ATR)")
        
        if ai_mode in ["AI-only (XGBoost)", "ZigZag + AI onay"]:
            if str(ai_thr_mode).startswith("Manuel"):
                ai_train_bars_default = _INITIAL_CONFIG.get("ai_train_bars", 8000)
                ai_train_bars = st.slider(
                    "AI Maksimum Eğitim Bar Sayısı", 
                    300, 10000, ai_train_bars_default, 100, 
                    key="ai_train_bars",
                    help="AI modelini eğitmek için kullanılacak *en fazla* bar sayısı."
                )
            else:
                # Otomatik modda bilgi göster
                interval_str = st.session_state.get("interval_select", "15m")
                _, _, auto_train_bars = get_interval_thresholds(interval_str, "range")
                st.info(f"📊 Otomatik: {interval_str} bar aralığı için TrainBars = **{auto_train_bars}**")
    else:
        ai_mode = "ZigZag-only"; ai_train_bars = 8000; ai_train_mode = "Riskli (300 Bar)"

    st.subheader("Piyasa Tarayıcı (Scanner)")
    enable_scanner_default = _INITIAL_CONFIG.get("enable_scanner", False)
    enable_scanner = st.checkbox("Watchlist'i Otomatik Güncelle", enable_scanner_default, key="enable_scanner")
    
    scanner_quote_options = ["TRY", "USDT"]
    scanner_quote_default_index = 0 if exchange == "Binance TR" else 1
    if _INITIAL_CONFIG.get("scanner_quote"): scanner_quote_default_index = scanner_quote_options.index(_INITIAL_CONFIG["scanner_quote"])
    scanner_quote = st.selectbox("Taranacak Piyasa", scanner_quote_options, index=scanner_quote_default_index, key="scanner_quote")
    
    scanner_top_n_default = _INITIAL_CONFIG.get("scanner_top_n", 7)
    scanner_top_n = st.number_input("Taranacak Top Sembol Sayısı", 1, 50, scanner_top_n_default, key="scanner_top_n")
    
    # Tarama Modu
    scanner_mode_options = ["Dengeli", "En Çok Yükselenler", "Volatil + Likit"]
    scanner_mode_default = _INITIAL_CONFIG.get("scanner_mode", "En Çok Yükselenler")
    scanner_mode_index = scanner_mode_options.index(scanner_mode_default) if scanner_mode_default in scanner_mode_options else 0
    scanner_mode = st.selectbox("Tarama Modu", scanner_mode_options, index=scanner_mode_index, key="scanner_mode",
                                help="Dengeli: Volatilite+Momentum+Likidite dengesi | Volatil+Likit: Trading için ideal | En Çok Yükselenler: Sadece momentum")
    
    scanner_min_vol_default_calc = 500000 if scanner_quote == "TRY" else 1000000
    scanner_min_vol_default = _INITIAL_CONFIG.get("scanner_min_vol", scanner_min_vol_default_calc)
    scanner_min_vol = st.number_input(f"Min 24s Hacim ({scanner_quote})", 100000, 1000000000, scanner_min_vol_default, 50000, key="scanner_min_vol")
    
    scanner_interval_min_default = _INITIAL_CONFIG.get("scanner_interval_min", 30)
    scanner_interval_min = st.slider("Tarama Sıklığı (Dakika)", 5, 240, scanner_interval_min_default, 5, key="scanner_interval_min")
    if enable_scanner:
        st.caption(f"Watchlist her {scanner_interval_min} dakikada bir en çok yükselen {scanner_top_n} {scanner_quote} sembolü ile güncellenecek.")
        
        col_scan1, col_scan2 = st.columns(2)
        
        with col_scan1:
            # ✅ v44: Şimdi Tara butonu - debounce ile çift tıklama önleme
            if st.button("🔄 Şimdi Tara", key="force_scan_btn"):
                last_scan_click = st.session_state.get("_last_scan_click", 0)
                if time.time() - last_scan_click < 5:
                    st.warning("⏳ Lütfen bekleyin, tarama devam ediyor...")
                else:
                    st.session_state["_last_scan_click"] = time.time()
                    with _global_status_lock:
                        _GLOBAL_DATA_STORE["status"]['last_scan_time'] = 0
                    # Global cache'leri temizle
                    with _TOP_MOVERS_CACHE_LOCK:
                        _TOP_MOVERS_CACHE["data"].clear()
                        _TOP_MOVERS_CACHE["time"].clear()
                    with _KLINE_CACHE_LOCK:
                        _KLINE_CACHE["data"].clear()
                        _KLINE_CACHE["time"].clear()
                    with _AI_PREDICTION_CACHE_LOCK:
                        _AI_PREDICTION_CACHE["data"].clear()
                        _AI_PREDICTION_CACHE["time"].clear()
                    st.success("✅ Tarama başlatıldı")
                    st.rerun()
        
        with col_scan2:
            # ✅ v10.34: Tüm cache'leri temizle (Feb 2025 sorunu için)
            if st.button("🗑️ Derin Temizlik", key="deep_clean_btn", help="Tüm Streamlit cache'lerini temizler. Feb 2025 gibi eski veri görüyorsanız kullanın."):
                try:
                    # Global cache'leri temizle
                    with _KLINE_CACHE_LOCK:
                        _KLINE_CACHE["data"].clear()
                        _KLINE_CACHE["time"].clear()
                    with _AI_PREDICTION_CACHE_LOCK:
                        _AI_PREDICTION_CACHE["data"].clear()
                        _AI_PREDICTION_CACHE["time"].clear()
                    with _TOP_MOVERS_CACHE_LOCK:
                        _TOP_MOVERS_CACHE["data"].clear()
                        _TOP_MOVERS_CACHE["time"].clear()
                    # Streamlit cache'lerini de temizle
                    st.cache_resource.clear()
                    st.cache_data.clear()
                    # Session flag'ini güncelle
                    st.session_state["_atlas_cache_cleared"] = time.time()
                    st.success("✅ TÜM CACHE TEMİZLENDİ! Sayfa yenilenecek...")
                    time.sleep(1)
                    st.rerun()
                except Exception as e:
                    st.error(f"Cache temizleme hatası: {e}")

    st.subheader("Bildirim & İşlem")
    enable_telegram_default = _INITIAL_CONFIG.get("enable_telegram_checkbox", False)
    enable_telegram = st.checkbox("Telegram Bildirimi Gönder", enable_telegram_default, key="enable_telegram_checkbox")
    
    telegram_token_default = _INITIAL_CONFIG.get("telegram_token_input", "")
    telegram_token = st.text_input("Telegram Bot Token", type="password", key="telegram_token_input", value=telegram_token_default)
    
    telegram_chat_id_default = _INITIAL_CONFIG.get("telegram_chat_id_input", "")
    telegram_chat_id = st.text_input("Telegram Chat ID", key="telegram_chat_id_input", value=telegram_chat_id_default)
    if st.button("Telegram Test Mesajı Gönder"):
        if telegram_token and telegram_chat_id:
            send_telegram(f"**ATLAS Test Mesajı ({now_tr_str()})**\n\nTelegram ayarları başarılı gözüküyor.", is_test=True)
            st.success("Test mesajı gönderildi.")
        else:
            st.error("Lütfen Telegram Bot Token ve Chat ID alanlarını doldurun.")
            
    webhook_url_default = _INITIAL_CONFIG.get("webhook_url", "")
    webhook_url = st.text_input("Webhook URL (Opsiyonel)", type="password", key="webhook_url", value=webhook_url_default)

    st.subheader("Auto-Trade Ayarları")
    # --- BURAYI EKLEYİN ---
    enable_auto_trade = st.checkbox("Auto-Trade'i Etkinleştir", False, key="enable_auto_trade")
    if enable_auto_trade:
        st.warning("DİKKAT: Auto-Trade aktif! Bot sinyal geldiğinde işlem yapacak.")
    # --- EKLEME SONU ---
    
    # +++ YENİ EKLENDİ +++
    max_open_positions = st.number_input(
        "Maks. Açık Pozisyon Sayısı", 1, 100, 3, 
        key="max_open_positions",
        help="Botun aynı anda açmasına izin verilen maksimum LONG pozisyon sayısı."
    )
    # +++ YENİ EKLENDİ SONU +++
    
    use_websocket_default = _INITIAL_CONFIG.get("use_ws", True)
    use_websocket = st.checkbox("WebSocket Kullan (Anlık Fiyat)", use_websocket_default, key="use_ws")
    if not use_websocket:
        st.caption("WS kapalı. Fiyatlar REST API ile 10sn'de bir çekilecek.")
        
    dry_run = st.checkbox("Dry-Run (Sadece Alarm/Log)", True, key="dry_run")
    if not dry_run:
        st.warning("Gerçek alım satım açık! Riskleri anladığınızdan emin olun.")
    # globals() atamaları kaldırıldı. Ayar 'sync_settings_to_global' 
    # tarafından alınıp thread-safe store'a yazılacak.

    trade_amount_type_default = _INITIAL_CONFIG.get("trade_amount_type", "Sabit Miktar")
    trade_amount_type = st.radio("İşlem Büyüklüğü", ["Yüzdesel (%)", "Sabit Miktar"], 
                                 index=["Yüzdesel (%)", "Sabit Miktar"].index(trade_amount_type_default), 
                                 key="trade_amount_type")
    
    if trade_amount_type == "Yüzdesel (%)":
        trade_amount_pct_default = _INITIAL_CONFIG.get("trade_amount_pct", 10.0)
        trade_amount = st.slider("Yüzde (Quote varlığının %'si)", 1, 100, trade_amount_pct_default, key="trade_amount_pct")
    else:
        default_quote = scanner_quote if enable_scanner else ("TRY" if exchange == "Binance TR" else "USDT")
        trade_amount_fixed_default = _INITIAL_CONFIG.get("trade_amount_fixed", 50.0)
        trade_amount = st.number_input(f"Sabit Miktar ({default_quote})", 10.0, 100000.0, trade_amount_fixed_default, 10.0, key="trade_amount_fixed")
    
    slip_block_thr_pct_default = _INITIAL_CONFIG.get("slip_block_thr_pct", 0.5)
    slip_block_thr_pct = st.slider("Kayma Engelleme Eşiği (%)", 0.0, 3.0, slip_block_thr_pct_default, 0.1, key="slip_block_thr_pct")

    # ✅ v76.1 YENİ: Dinamik Kayma Eşiği
    st.markdown("---")
    st.markdown("##### 🔄 Dinamik Kayma Eşiği")
    
    dynamic_slip_enabled_default = _INITIAL_CONFIG.get("dynamic_slip_enabled", True)
    dynamic_slip_enabled = st.checkbox(
        "Dinamik Kayma Eşiği Aktif",
        dynamic_slip_enabled_default,
        key="dynamic_slip_enabled",
        help="Kayma engellendiğinde kademeli eşik artışı ile tekrar dene. Backtest'te +185% vs +5% iyileşme!"
    )
    
    if dynamic_slip_enabled:
        col1, col2 = st.columns(2)
        with col1:
            dynamic_slip_base_default = _INITIAL_CONFIG.get("dynamic_slip_base", 0.05)
            dynamic_slip_base = st.slider(
                "Temel Eşik (%)",
                0.01, 0.20, dynamic_slip_base_default, 0.01,
                key="dynamic_slip_base",
                help="İlk deneme eşiği. Seviyeler: Base → 2x → 3x → 4x"
            )
        with col2:
            dynamic_slip_delay_default = _INITIAL_CONFIG.get("dynamic_slip_delay", 5.0)
            dynamic_slip_delay = st.slider(
                "Retry Bekleme (sn)",
                1.0, 15.0, dynamic_slip_delay_default, 1.0,
                key="dynamic_slip_delay",
                help="Denemeler arası bekleme süresi"
            )
        
        # Eşik seviyelerini göster
        levels = [dynamic_slip_base * m for m in [1.0, 2.0, 3.0, 4.0]]
        st.caption(f"Eşikler: %{levels[0]:.2f} → %{levels[1]:.2f} → %{levels[2]:.2f} → %{levels[3]:.2f}")
    else:
        st.caption("Dinamik eşik kapalı. Sabit kayma eşiği kullanılacak.")

    st.subheader("SL/TP Ayarları")
    enable_sl_tp_default = _INITIAL_CONFIG.get("enable_sl_tp", False)
    enable_sl_tp = st.checkbox("SL/TP Takibini Aç", enable_sl_tp_default, key="enable_sl_tp")
    
    # ═══════════════════════════════════════════════════════════════════════════════
    # ✅ v8 YENİ: Akıllı Preset (Coin Tanıma) + Manuel Override
    # ═══════════════════════════════════════════════════════════════════════════════
    smart_preset_default = _INITIAL_CONFIG.get("smart_preset_enabled", True)
    smart_preset_enabled = st.checkbox(
        "🎯 Akıllı Preset (Coin tanıma)",
        smart_preset_default,
        key="smart_preset_enabled",
        help="Açık: Bilinen coinler için backtest sonuçlarından optimal SL/TP otomatik uygulanır"
    )
    
    # Coin SL/TP Override Expander
    with st.expander("⚙️ Coin SL/TP Override", expanded=False):
        st.caption("Belirli bir coin için özel SL/TP ayarı yapın")
        
        # Mevcut watchlist'ten coin seç
        current_watchlist = st.session_state.get("watchlist", ["BTCTRY", "ETHUSDT", "SOLUSDT"])
        all_coins = list(set(current_watchlist + list(COIN_SL_TP_PRESETS.keys())))
        all_coins.sort()
        
        selected_coin = st.selectbox(
            "Coin Seç",
            ["-- Seçiniz --"] + all_coins,
            key="override_coin_select"
        )
        
        if selected_coin and selected_coin != "-- Seçiniz --":
            # Mevcut override veya preset bilgisini göster
            current_overrides = st.session_state.get("coin_sltp_overrides", {})
            
            if selected_coin in current_overrides:
                override = current_overrides[selected_coin]
                exit_str = f" EXIT={override.get('exit', '-')}" if 'exit' in override else ""
                st.success(f"✅ Manuel override aktif: {override['mode']} SL={override['sl']} TP={override['tp']}{exit_str}")
            elif selected_coin in COIN_SL_TP_PRESETS:
                preset = COIN_SL_TP_PRESETS[selected_coin]
                mode_str = f"ATR {preset['sl']}×/{preset['tp']}×" if preset['mode'] == 'ATR' else f"Sabit %{preset['sl']}/%{preset['tp']}"
                st.info(f"📊 Önerilen Preset ({preset['desc']}): **{mode_str}** | EXIT={preset.get('exit', 60)}")
            else:
                st.warning("⚠️ Bu coin için preset yok, global ayarlar kullanılacak")
            
            # Override modu seç
            override_choice = st.radio(
                "SL/TP Kaynağı",
                ["🎯 Öneriyi/Global kullan", "✏️ Manuel ayar"],
                key=f"override_choice_{selected_coin}",
                horizontal=True
            )
            
            if override_choice == "✏️ Manuel ayar":
                col_ov1, col_ov2 = st.columns(2)
                with col_ov1:
                    override_mode = st.radio(
                        "Mod",
                        ["FIXED", "ATR"],
                        key=f"override_mode_{selected_coin}",
                        horizontal=True
                    )
                with col_ov2:
                    if override_mode == "FIXED":
                        st.caption("Sabit % değerler")
                    else:
                        st.caption("ATR çarpanları")
                
                col_sl, col_tp = st.columns(2)
                with col_sl:
                    if override_mode == "FIXED":
                        override_sl = st.number_input("SL (%)", 1.0, 10.0, 3.0, 0.5, key=f"ov_sl_{selected_coin}")
                    else:
                        override_sl = st.number_input("SL (ATR×)", 1.0, 5.0, 3.0, 0.5, key=f"ov_sl_{selected_coin}")
                with col_tp:
                    if override_mode == "FIXED":
                        override_tp = st.number_input("TP (%)", 2.0, 15.0, 9.0, 0.5, key=f"ov_tp_{selected_coin}")
                    else:
                        override_tp = st.number_input("TP (ATR×)", 2.0, 10.0, 6.0, 0.5, key=f"ov_tp_{selected_coin}")
                
                # v16: EXIT eşiği eklendi
                default_exit = 60
                if selected_coin in COIN_SL_TP_PRESETS:
                    default_exit = COIN_SL_TP_PRESETS[selected_coin].get('exit', 60)
                override_exit = st.slider("🔴 EXIT Eşiği", 25, 70, default_exit, 5, key=f"ov_exit_{selected_coin}")
                
                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    if st.button("💾 Override Kaydet", key=f"save_ov_{selected_coin}"):
                        if "coin_sltp_overrides" not in st.session_state:
                            st.session_state["coin_sltp_overrides"] = {}
                        st.session_state["coin_sltp_overrides"][selected_coin] = {
                            'mode': override_mode,
                            'sl': override_sl,
                            'tp': override_tp,
                            'exit': override_exit,  # v16: EXIT eklendi
                            'source': 'manual_override'
                        }
                        st.success(f"✅ {selected_coin} override kaydedildi!")
                        st.rerun()
                
                with col_btn2:
                    if selected_coin in current_overrides:
                        if st.button("🗑️ Override Sil", key=f"del_ov_{selected_coin}"):
                            del st.session_state["coin_sltp_overrides"][selected_coin]
                            st.success(f"🗑️ {selected_coin} override silindi!")
                            st.rerun()
        
        # Mevcut override'ları listele
        current_overrides = st.session_state.get("coin_sltp_overrides", {})
        if current_overrides:
            st.divider()
            st.caption("📋 Aktif Override'lar:")
            for coin, ov in current_overrides.items():
                mode_str = f"ATR {ov['sl']}×/{ov['tp']}×" if ov['mode'] == 'ATR' else f"Sabit %{ov['sl']}/%{ov['tp']}"
                exit_str = f" EXIT={ov.get('exit', '-')}" if 'exit' in ov else ""
                st.text(f"  • {coin}: {mode_str}{exit_str}")
    
    sl_tp_mode_default = _INITIAL_CONFIG.get("sl_tp_mode_radio", "Sabit SL/TP")
    sl_tp_mode = st.radio(
        "SL/TP Modu", ["Sabit SL/TP", "İz Süren Stop (Trailing SL)"],
        key="sl_tp_mode_radio", index=["Sabit SL/TP", "İz Süren Stop (Trailing SL)"].index(sl_tp_mode_default), horizontal=True,
    )
    is_trailing_mode = (sl_tp_mode == "İz Süren Stop (Trailing SL)")
    sl_label = "İz Sürme Mesafesi (%)" if is_trailing_mode else "Stop-Loss (%)"
    
    # ✅ v12.1 YENİ: ATR-based Dynamic SL/TP
    atr_sl_enabled_default = _INITIAL_CONFIG.get("atr_sl_enabled", False)
    atr_sl_enabled = st.checkbox(
        "📊 ATR-based Dinamik SL/TP",
        atr_sl_enabled_default,
        key="atr_sl_enabled",
        help="Açık: SL/TP değerleri piyasa volatilitesine göre otomatik ayarlanır. Yüksek volatilite = geniş SL/TP"
    )
    
    if atr_sl_enabled:
        col_atr1, col_atr2 = st.columns(2)
        with col_atr1:
            atr_sl_mult_default = _INITIAL_CONFIG.get("atr_sl_mult", 3.5)  # v52 GOLD
            atr_sl_mult = st.slider(
                "ATR SL Çarpanı", 1.0, 5.0, atr_sl_mult_default, 0.5,  # v52 GOLD: max 4.0→5.0
                key="atr_sl_mult",
                help="SL = ATR × bu değer. Örn: ATR=%1, Çarpan=2 → SL=%2"
            )
        with col_atr2:
            atr_tp_mult_default = _INITIAL_CONFIG.get("atr_tp_mult", 7.0)  # ✅ BACKTEST UYUMLU: 7.0
            atr_tp_mult = st.slider(
                "ATR TP Çarpanı", 1.5, 19.0, atr_tp_mult_default, 0.5,
                key="atr_tp_mult",
                help="TP = ATR × bu değer. Risk:Ödül = TP/SL"
            )
        st.caption(f"💡 Dinamik R:R = {atr_tp_mult/atr_sl_mult:.1f}:1")
        
        # ✅ v12.1: Gerçek zamanlı ATR SL/TP değerlerini göster
        try:
            dynamic_sltp_all = _GLOBAL_DATA_STORE.get("dynamic_sltp", {})
            if dynamic_sltp_all:
                # İlk sembolün değerlerini örnek olarak göster
                sample_symbol = list(dynamic_sltp_all.keys())[0] if dynamic_sltp_all else None
                if sample_symbol:
                    sample_data = dynamic_sltp_all[sample_symbol]
                    sample_sl = sample_data.get("sl_pct", 0)
                    sample_tp = sample_data.get("tp_pct", 0)
                    st.info(f"📊 **Güncel ATR Değerleri** ({sample_symbol}): SL = %{sample_sl:.2f} | TP = %{sample_tp:.2f}")
        except:
            pass
    
    sl_pct_default = _INITIAL_CONFIG.get("sl_pct", 0.03 if is_trailing_mode else 2.0)  # ✅ v75: Trailing modda %0.03 varsayılan
    # ✅ v12.1: ATR-based açıkken SL slider'ı her modda disabled
    # ✅ v75: Trailing modda min=0.01, step=0.01 (optimize: %0.03)
    sl_min = 0.01 if is_trailing_mode else 0.1
    sl_step = 0.01 if is_trailing_mode else 0.1
    stop_loss_pct = st.slider(sl_label, sl_min, 10.0, sl_pct_default, sl_step, key="sl_pct",
                               disabled=atr_sl_enabled)
    
    # ✅ v12.1: ATR-based + Trailing modunda bilgi mesajı (gerçek değerle)
    if atr_sl_enabled and is_trailing_mode:
        try:
            dynamic_sltp_all = _GLOBAL_DATA_STORE.get("dynamic_sltp", {})
            if dynamic_sltp_all:
                sample_symbol = list(dynamic_sltp_all.keys())[0]
                sample_sl = dynamic_sltp_all[sample_symbol].get("sl_pct", 0)
                st.caption(f"📊 ATR-based açık: İz sürme mesafesi ATR×{atr_sl_mult:.1f} = **%{sample_sl:.2f}** ({sample_symbol})")
            else:
                st.caption(f"📊 ATR-based açık: İz sürme mesafesi ATR×{atr_sl_mult:.1f} olarak dinamik hesaplanır.")
        except:
            st.caption(f"📊 ATR-based açık: İz sürme mesafesi ATR×{atr_sl_mult:.1f} olarak dinamik hesaplanır.")
    
    tp_pct_default = _INITIAL_CONFIG.get("tp_pct", 3.0)
    take_profit_pct = st.slider(
        "Take-Profit (%)", 0.1, 10.0, tp_pct_default, 0.1,
        key="tp_pct", disabled=is_trailing_mode or atr_sl_enabled
    )
    if is_trailing_mode and not atr_sl_enabled:
        st.caption(f"İz Süren Stop modunda, 'Take-Profit' kullanılmaz. Stop, zirveden %{stop_loss_pct} aşağıda fiyatı takip eder.")
    elif is_trailing_mode and atr_sl_enabled:
        try:
            dynamic_sltp_all = _GLOBAL_DATA_STORE.get("dynamic_sltp", {})
            if dynamic_sltp_all:
                sample_symbol = list(dynamic_sltp_all.keys())[0]
                sample_sl = dynamic_sltp_all[sample_symbol].get("sl_pct", 0)
                st.caption(f"İz Süren Stop + ATR: Trailing mesafesi **%{sample_sl:.2f}** ({sample_symbol} için)")
            else:
                st.caption(f"İz Süren Stop + ATR modunda, trailing mesafesi ATR×{atr_sl_mult:.1f} olarak dinamik hesaplanır.")
        except:
            st.caption(f"İz Süren Stop + ATR modunda, trailing mesafesi ATR×{atr_sl_mult:.1f} olarak dinamik hesaplanır.")
    
    # ✅ v12.1 YENİ: Partial Take Profit
    partial_tp_enabled_default = _INITIAL_CONFIG.get("partial_tp_enabled", False)
    partial_tp_enabled = st.checkbox(
        "📈 Partial Take Profit (Kademeli Kâr Al)",
        partial_tp_enabled_default,
        key="partial_tp_enabled",
        disabled=is_trailing_mode,
        help="Açık: Pozisyonun %50'si TP1'de kapatılır, SL breakeven'a çekilir, kalan %50 TP2'de kapatılır"
    )
    
    if partial_tp_enabled and not is_trailing_mode:
        col_ptp1, col_ptp2 = st.columns(2)
        with col_ptp1:
            partial_tp1_mult_default = _INITIAL_CONFIG.get("partial_tp1_mult", 1.5)
            partial_tp1_mult = st.slider(
                "TP1 Çarpanı (×SL)", 1.0, 10.0, partial_tp1_mult_default, 0.25,  # v16: max 2.5 → 10.0
                key="partial_tp1_mult",
                help="İlk %50 bu seviyede kapatılır. SL=%3 ve Çarpan=3 → TP1=%9"
            )
        with col_ptp2:
            partial_tp2_mult_default = _INITIAL_CONFIG.get("partial_tp2_mult", 3.0)
            partial_tp2_mult = st.slider(
                "TP2 Çarpanı (×SL)", 2.0, 20.0, partial_tp2_mult_default, 0.5,  # v16: max 5.0 → 20.0
                key="partial_tp2_mult",
                help="Kalan %50 bu seviyede kapatılır"
            )
        st.caption(f"💡 TP1=%{stop_loss_pct * partial_tp1_mult:.1f} (%50), TP2=%{stop_loss_pct * partial_tp2_mult:.1f} (%50)")
    
    # ✅ v12.1 YENİ: Smart Exit (Akıllı Çıkış Sistemi)
    st.markdown("---")
    st.markdown("##### 🎯 Smart Exit (Akıllı Çıkış)")
    smart_exit_enabled_default = _INITIAL_CONFIG.get("smart_exit_enabled", False)
    smart_exit_enabled = st.checkbox(
        "🎯 Smart Exit (Akıllı Çıkış)",
        smart_exit_enabled_default,
        key="smart_exit_enabled",
        help="Kademeli RSI, Bollinger taşma, Volume Climax, Divergence ile akıllı çıkış. ⚠️ Bar Aralığı verisini kullanır!"
    )
    
    if smart_exit_enabled:
        st.caption("📊 **Kademeli RSI Stratejisi** - Spot piyasada erken satışı önler")
        
        # ✅ v51: Timeframe preset seçimi
        col_preset1, col_preset2 = st.columns(2)
        with col_preset1:
            if st.button("⏰ 1h/4h Preset", use_container_width=True, help="RSI: 85/80/70, BB: 2.0%, Vol: 3.0x"):
                st.session_state["rsi_climax"] = 85
                st.session_state["rsi_danger"] = 80
                st.session_state["rsi_warning"] = 70
                st.session_state["bb_exit_pct"] = 2.0
                st.session_state["volume_climax_mult"] = 3.0
                st.rerun()
        with col_preset2:
            if st.button("⚡ 5m Preset", use_container_width=True, help="RSI: 80/75/65, BB: 1.0%, Vol: 2.0x"):
                st.session_state["rsi_climax"] = 80
                st.session_state["rsi_danger"] = 75
                st.session_state["rsi_warning"] = 65
                st.session_state["bb_exit_pct"] = 1.0
                st.session_state["volume_climax_mult"] = 2.0
                st.rerun()
        
        col_se1, col_se2, col_se3 = st.columns(3)
        with col_se1:
            rsi_climax_default = _INITIAL_CONFIG.get("rsi_climax", 85)
            rsi_climax = st.slider(
                "🔴 RSI Climax", 75, 99, rsi_climax_default, 1,
                key="rsi_climax",
                help="Bu seviyede HARD EXIT - Soru sorma sat! (Tepe noktası)"
            )
        with col_se2:
            rsi_danger_default = _INITIAL_CONFIG.get("rsi_danger", 80)
            rsi_danger = st.slider(
                "🟠 RSI Danger", 70, 90, rsi_danger_default, 5,  # v16: max 85 → 90
                key="rsi_danger",
                help="Bu seviyede divergence varsa sat, yoksa stop daralt"
            )
        with col_se3:
            rsi_warning_default = _INITIAL_CONFIG.get("rsi_warning", 70)
            rsi_warning = st.slider(
                "🟡 RSI Warning", 60, 90, rsi_warning_default, 5,  # v16: max 75 → 90
                key="rsi_warning",
                help="TP1 bölgesi - Dikkatli ol, divergence ara"
            )
        
        col_bb1, col_bb2 = st.columns(2)
        with col_bb1:
            bb_exit_pct_default = _INITIAL_CONFIG.get("bb_exit_pct", 2.0)
            bb_exit_pct = st.slider(
                "BB Taşma Eşiği (%)", 0.5, 5.0, bb_exit_pct_default, 0.5,
                key="bb_exit_pct",
                help="Fiyat BB'nin bu % üstüne çıkarsa + RSI yüksekse sat"
            )
        with col_bb2:
            volume_climax_mult_default = _INITIAL_CONFIG.get("volume_climax_mult", 3.0)
            volume_climax_mult = st.slider(
                "Volume Climax (×)", 2.0, 5.0, volume_climax_mult_default, 0.5,
                key="volume_climax_mult",
                help="Volume ortalamanın bu katına çıkarsa dikkat"
            )
        
        # v16: Volume Climax otomatik satış seçeneği
        volume_climax_auto_default = _INITIAL_CONFIG.get("volume_climax_auto", False)
        volume_climax_auto = st.checkbox(
            "📊 Volume Climax Otomatik Satış",
            volume_climax_auto_default,
            key="volume_climax_auto",
            help="Açık: Volume Climax olduğunda otomatik sat. Kapalı: Sadece Telegram uyarısı"
        )
        
        smart_exit_auto_default = _INITIAL_CONFIG.get("smart_exit_auto", False)
        smart_exit_auto = st.checkbox(
            "⚡ Otomatik Smart Exit",
            smart_exit_auto_default,
            key="smart_exit_auto",
            help="Açık: RSI Climax ve CRITICAL sinyallerde otomatik satış"
        )
        
        st.markdown("""
        <small>
        <b>Strateji:</b><br>
        • RSI < 70: Trailing Stop ile takip<br>
        • RSI 70-80: Divergence varsa %50 sat (TP1)<br>
        • RSI 80-85: Divergence varsa tam sat, yoksa stop %0.5'e daralt<br>
        • RSI 85+: HARD EXIT - Soru sorma sat!
        </small>
        """, unsafe_allow_html=True)
    
    # ✅ v91 YENİ: FLAG_EXIT (Gaz Pedalı Stratejisi)
    st.markdown("---")
    st.markdown("##### 🚩 FLAG_EXIT (Gaz Pedalı)")
    flag_exit_enabled_default = _INITIAL_CONFIG.get("flag_exit_enabled", False)
    flag_exit_enabled = st.checkbox(
        "🚩 FLAG_EXIT Aktif",
        flag_exit_enabled_default,
        key="flag_exit_enabled",
        help="BUY sinyali + tüm filtreler OK = Devam. Herhangi biri FAIL = Çık"
    )
    
    if flag_exit_enabled:
        st.markdown("""
        <small>
        <b>6 Filtre (Gaz Pedalı):</b><br>
        • RSI 15m: 35-95 aralığında<br>
        • RSI 1h ≥ 65<br>
        • RSI 4h ≥ 35<br>
        • MACD Rising (histogram > 0 ve yükseliyor)<br>
        • DIV_BLOCK (bearish divergence yok)<br>
        • STM_BLOCK (kısa vadeli düşüş yok)<br>
        <b>→ Herhangi biri başarısız = Hemen çık!</b>
        </small>
        """, unsafe_allow_html=True)
    
    # ✅ v12.1 YENİ: Volatilite-bazlı Position Sizing
    vol_sizing_enabled_default = _INITIAL_CONFIG.get("vol_sizing_enabled", False)
    vol_sizing_enabled = st.checkbox(
        "📉 Volatilite-bazlı Position Sizing",
        vol_sizing_enabled_default,
        key="vol_sizing_enabled",
        help="Açık: Yüksek volatilitede küçük pozisyon, düşük volatilitede büyük pozisyon. Sabit risk, değişken pozisyon."
    )
    
    # ✅ v17: Smart Position Sizing (Score + Regime + DD)
    smart_sizing_enabled_default = _INITIAL_CONFIG.get("smart_sizing_enabled", False)
    smart_sizing_enabled = st.checkbox(
        "🎯 Akıllı Position Sizing (Score/Regime/DD)",
        smart_sizing_enabled_default,
        key="smart_sizing_enabled",
        help="Yüksek skor → büyük pozisyon, RANGE/BEAR → küçük pozisyon, üst üste kayıp → koruma modu"
    )
    
    if vol_sizing_enabled or smart_sizing_enabled:
        base_risk_pct_default = _INITIAL_CONFIG.get("base_risk_pct", 2.0)
        base_risk_pct = st.slider(
            "İşlem Başı Risk (%)", 0.5, 5.0, base_risk_pct_default, 0.5,
            key="base_risk_pct",
            help="Her işlemde maksimum kaybedilecek miktar. Pozisyon boyutu = Risk$ / SL%"
        )
        # ✅ v12.1: Dinamik hesaplama örneği
        example_balance = 1000
        example_sl = stop_loss_pct if not atr_sl_enabled else 2.0  # ATR varsa tahmini
        example_position = example_balance * base_risk_pct / example_sl
        sl_source = "ATR dinamik" if atr_sl_enabled else f"%{example_sl:.1f}"
        st.caption(f"💡 Örnek: ${example_balance} bakiye, %{base_risk_pct} risk, SL={sl_source} → ~${example_position:.0f} pozisyon")
        if atr_sl_enabled:
            st.caption("📊 ATR-based açık: Gerçek pozisyon boyutu piyasa volatilitesine göre değişir.")
        
        # ✅ v17: Smart Sizing detayları
        if smart_sizing_enabled:
            with st.expander("⚙️ Akıllı Sizing Çarpanları"):
                st.markdown("""
                **Skor Çarpanları:**
                - Skor ≥70: **1.5x** pozisyon
                - Skor 60-70: **1.0x** pozisyon (normal)
                - Skor <60: **0.7x** pozisyon
                
                **Rejim Çarpanları:**
                - BULL: **1.0x** (normal)
                - RANGE: **0.6x** (küçült)
                - BEAR: **0.4x** (çok küçült)
                
                **Koruma Modu:**
                - 3+ üst üste kayıp: **0.5x** pozisyon
                """)
                
                # Son üst üste kayıp
                consec_losses = get_consecutive_losses()
                if consec_losses >= 3:
                    st.warning(f"⚠️ Üst üste {consec_losses} kayıp - Koruma modu aktif (0.5x)")
                elif consec_losses > 0:
                    st.info(f"ℹ️ Son {consec_losses} trade kayıp")
    
    # ✅ v17: Kill-Switch (Otomatik Koruma)
    st.divider()
    st.markdown("##### 🛡️ Kill-Switch (Otomatik Koruma)")
    
    ks_mgr = get_kill_switch_manager()
    
    kill_switch_enabled_default = _INITIAL_CONFIG.get("kill_switch_enabled", False)
    kill_switch_enabled = st.checkbox(
        "🛡️ Kill-Switch Aktif",
        kill_switch_enabled_default,
        key="kill_switch_enabled",
        help="Kötü performansta trading'i otomatik durdurur"
    )
    ks_mgr.config["enabled"] = kill_switch_enabled
    
    if kill_switch_enabled:
        ks_col1, ks_col2 = st.columns(2)
        with ks_col1:
            ks_max_loss = st.number_input(
                "Max Üst Üste Kayıp", 3, 10, 
                int(ks_mgr.config.get("max_consecutive_loss", 5)),
                key="ks_max_consecutive_loss",
                help="Bu kadar üst üste kayıptan sonra trading duraklar"
            )
            ks_mgr.config["max_consecutive_loss"] = ks_max_loss
            
        with ks_col2:
            ks_pause_duration = st.number_input(
                "Pause Süresi (dk)", 15, 240, 
                int(ks_mgr.config.get("pause_duration_minutes", 60)),
                step=15,
                key="ks_pause_duration",
                help="Trading ne kadar süre duraksın"
            )
            ks_mgr.config["pause_duration_minutes"] = ks_pause_duration
        
        # Kill-Switch durumu göster
        ks_status = ks_mgr.get_status()
        if ks_status.get("is_paused"):
            remaining = ""
            if ks_status.get("pause_until"):
                try:
                    pause_until = datetime.fromisoformat(ks_status["pause_until"])
                    remaining_sec = (pause_until - datetime.now()).total_seconds()
                    remaining = f" ({remaining_sec/60:.0f} dk kaldı)"
                except:
                    pass
            st.error(f"⏸️ Trading DURAKLATILDI{remaining}: {ks_status.get('pause_reason', '')}")
            if st.button("🔓 Pause'u Kaldır", key="ks_force_enable"):
                ks_mgr.force_enable()
                _rerun()
        
        if ks_status.get("paused_coins"):
            st.warning(f"⏸️ Duraklatılmış coinler: {', '.join(ks_status['paused_coins'].keys())}")
        
        if ks_status.get("total_pauses", 0) > 0:
            st.caption(f"📊 Toplam {ks_status['total_pauses']} kez pause tetiklendi")

    # ✅ v10.52: LWM RE-ENTRY AYARLARI (SL/TP bölümünde)
    if HAS_LWM_REENTRY:
        st.divider()
        lwm_mgr = get_lwm_manager()
        
        # ✅ SL sonrası LWM (mevcut) - v75 OPTİMİZE: AÇIK
        lwm_enabled_default = _INITIAL_CONFIG.get("lwm_enabled", True)  # ✅ v75 OPTİMİZE: True
        lwm_enabled = st.checkbox(
            "🔄 LWM Re-entry (Dip Sonrası Tekrar Giriş)",
            value=lwm_mgr.config.get("enabled", lwm_enabled_default),
            key="lwm_enabled_checkbox",
            help="SL tetiklendikten sonra, AI hala yükseliş sinyali veriyorsa dip fiyattan tekrar giriş yapar"
        )
        
        # Config güncelle - ✅ v53.52 FIX: if koşulu kaldırıldı, her zaman güncelle (race condition fix)
        lwm_mgr.config["enabled"] = lwm_enabled
        
        # ✅ v4 YENİ: SELL sonrası LWM - v75 OPTİMİZE: AÇIK
        lwm_sell_enabled_default = _INITIAL_CONFIG.get("lwm_sell_enabled", True)  # ✅ v75 OPTİMİZE: True
        lwm_sell_enabled = st.checkbox(
            "🔄 SELL Sonrası LWM Re-entry",
            value=lwm_mgr.config.get("sell_enabled", lwm_sell_enabled_default),
            key="lwm_sell_enabled_checkbox",
            help="SELL sinyali ile çıkış sonrası, fiyat düşerse dip fiyattan tekrar giriş yapar"
        )
        lwm_mgr.config["sell_enabled"] = lwm_sell_enabled
        
        if lwm_enabled or lwm_sell_enabled:
            # Slider'lar - ✅ v75 OPTİMİZE değerler
            lwm_reentry_default = _INITIAL_CONFIG.get("lwm_reentry_thr", 0.7)  # ✅ v75 OPTİMİZE: 0.7
            lwm_reentry_thr = st.slider(
                "LWM Re-entry Eşiği (%)",
                0.1, 5.0,  # ✅ v75: min 0.5 → 0.1
                float(lwm_mgr.config.get("reentry_threshold_pct", lwm_reentry_default)), 
                0.1,  # ✅ v75: step 0.1
                key="lwm_reentry_thr",
                help="Dip fiyattan bu kadar yükselince tekrar giriş yapılır (Optimize: %0.7)"
            )
            lwm_mgr.config["reentry_threshold_pct"] = lwm_reentry_thr
            
            lwm_min_drop_default = _INITIAL_CONFIG.get("lwm_min_drop", 0.5)  # ✅ v75 OPTİMİZE: 0.5
            lwm_min_drop = st.slider(
                "LWM Min Düşüş (%)",
                0.1, 10.0,  # ✅ v75: 1.0 → 0.1 min
                float(lwm_mgr.config.get("min_drop_from_sl_pct", lwm_min_drop_default)),
                0.1,  # ✅ v75: 0.5 → 0.1 step
                key="lwm_min_drop",
                help="Çıkış fiyatından en az bu kadar düşmesi gerekir (Optimize: %0.5)"
            )
            lwm_mgr.config["min_drop_from_sl_pct"] = lwm_min_drop
            
            # ✅ v53: Score Engine modunda label ve help değişir
            ai_mode_lwm = st.session_state.get("ai_mode", "Score Engine (MTF)")
            if ai_mode_lwm == "Score Engine (MTF)":
                lwm_ai_label = "LWM Skor Min Eşik"
                lwm_ai_help = "Skor bu altına düşerse (×100) takip durur. Örn: 0.50 → Skor 50, 0.75 → Skor 75 (0 = devre dışı)"
            else:
                lwm_ai_label = "LWM AI Min Eşik"
                lwm_ai_help = "P_UP bu altına düşerse takip durur (0 = devre dışı)"
            
            lwm_ai_min_default = _INITIAL_CONFIG.get("lwm_ai_min", 0.20)  # ✅ v75 OPTİMİZE: 0.20
            lwm_ai_min = st.slider(
                lwm_ai_label,
                0.0, 0.95,
                float(lwm_mgr.config.get("ai_min_threshold", lwm_ai_min_default)),
                0.01,  # ✅ v75: step 0.05 → 0.01 (daha hassas)
                key="lwm_ai_min",
                help=lwm_ai_help
            )
            lwm_mgr.config["ai_min_threshold"] = lwm_ai_min
            lwm_mgr.config["ai_start_threshold"] = lwm_ai_min  # ✅ v4 FIX: Aynı değeri kullan
            
            # ✅ v9 YENİ: Max Re-entry (number input) - v75 OPTİMİZE: 15
            lwm_max_reentry_default = _INITIAL_CONFIG.get("lwm_max_reentry", 15)  # ✅ v75 OPTİMİZE: 15
            lwm_max_reentry = st.number_input(
                "LWM Max Re-entry",
                min_value=1,
                max_value=90,
                value=int(lwm_mgr.config.get("max_reentry_count", lwm_max_reentry_default)),
                step=1,
                key="lwm_max_reentry",
                help="Aynı sembol için maksimum re-entry sayısı (Optimize: 15)"
            )
            lwm_mgr.config["max_reentry_count"] = lwm_max_reentry
            
            # ✅ v9 YENİ: Max Bekleme Yükselişi (%) - v75 OPTİMİZE: %3.0
            lwm_max_upside_default = _INITIAL_CONFIG.get("lwm_max_upside", 3.0)  # ✅ v75 OPTİMİZE: 3.0
            lwm_max_upside = st.slider(
                "LWM Max Bekleme Yükseliş (%)",
                0.5, 10.0,  # ✅ v75: min 1.0 → 0.5
                float(lwm_mgr.config.get("max_upside_abandon_pct", lwm_max_upside_default)),
                0.1,  # ✅ v75: step 0.5 → 0.1
                key="lwm_max_upside",
                help="Fiyat SL'den bu kadar yükselirse takibi bırak - tren kaçtı (Optimize: %3.0)"
            )
            lwm_mgr.config["max_upside_abandon_pct"] = lwm_max_upside
            
            # ✅ v52 YENİ: LWM Re-entry'de Global Filtreleri Kullan - v75 OPTİMİZE: KAPALI
            lwm_use_filters_default = _INITIAL_CONFIG.get("lwm_use_filters", False)  # ✅ v75 OPTİMİZE: False
            lwm_use_filters = st.checkbox(
                "🔒 Re-entry'de Global Filtreleri Kullan",
                value=lwm_use_filters_default,
                key="lwm_use_filters",
                help="Kapalı önerilir (Optimize). Açık: Re-entry öncesi Regime, SMC ve Leading gösterge filtreleri uygulanır."
            )
            
            # ✅ v53.67 YENİ: Leading Gösterge Filtreleri (lwm_use_filters altında)
            if lwm_use_filters:
                st.markdown("**📊 Leading (Öncü) Gösterge Filtreleri:**")
                
                # Bullish Divergence Filter
                lwm_bullish_div_filter = st.checkbox(
                    "📈 Bullish Divergence Filtresi",
                    value=_INITIAL_CONFIG.get("lwm_bullish_div_filter", False),
                    key="lwm_bullish_div_filter",
                    help="Fiyat düşerken RSI yükseliyorsa (dip dönüşü sinyali) re-entry izin ver"
                )
                
                # Buy Pressure (Volume Spike) Filter
                lwm_buy_pressure_filter = st.checkbox(
                    "📊 Alış Baskısı (Volume) Filtresi",
                    value=_INITIAL_CONFIG.get("lwm_buy_pressure_filter", False),
                    key="lwm_buy_pressure_filter",
                    help="Yüksek hacim + yeşil mum (büyük oyuncular alıyor) varsa re-entry izin ver"
                )
                
                # Bullish STM Filter
                lwm_bullish_stm_filter = st.checkbox(
                    "🚀 Kısa Vadeli Momentum Filtresi",
                    value=_INITIAL_CONFIG.get("lwm_bullish_stm_filter", False),
                    key="lwm_bullish_stm_filter",
                    help="Son 5 bar'da yukarı momentum varsa re-entry izin ver"
                )
                
                # Bullish Candle Pattern Filter
                lwm_bullish_candle_filter = st.checkbox(
                    "🕯️ Bullish Mum Formasyonu Filtresi",
                    value=_INITIAL_CONFIG.get("lwm_bullish_candle_filter", False),
                    key="lwm_bullish_candle_filter",
                    help="Hammer veya Bullish Engulfing tespit edilirse re-entry izin ver"
                )
                
                # ✅ v95 YENİ: UI BUY Sinyali Filtresi
                lwm_ui_buy_signal_filter = st.checkbox(
                    "🎯 UI BUY Sinyali Filtresi",
                    value=_INITIAL_CONFIG.get("lwm_ui_buy_signal_filter", True),  # Default AÇIK
                    key="lwm_ui_buy_signal_filter",
                    help="Watchlist'teki Sinyal sütununda BUY görünüyorsa re-entry izin ver (⚡ ÖNERİLEN)"
                )
                
                st.caption("⚠️ Leading filtreler açıkken, ilgili BULLISH sinyal gerekir")
            
            # Açıklama
            if lwm_enabled:
                st.caption(f"SL sonrası: Fiyat -%{lwm_min_drop:.1f} düşerse → Re-entry bekle | Fiyat +%{lwm_max_upside:.1f} yükselirse → AI'a devret")
            if lwm_sell_enabled:
                st.caption(f"SELL sonrası: Fiyat -%{lwm_min_drop:.1f} düşerse → Re-entry bekle | Fiyat +%{lwm_max_upside:.1f} yükselirse → AI'a devret")
            
            # Aktif takipler (varsa)
            tracking = lwm_mgr.get_all_tracking()
            if tracking:
                st.markdown("**📊 Aktif LWM Takipleri:**")
                # ✅ v70 FIX: Score Engine modunda "Skor", AI modunda "P_UP" göster
                current_mode = st.session_state.get("ai_mode_select", "Score Engine (MTF)")
                is_score_engine = "Score Engine" in str(current_mode)
                score_label = "Skor" if is_score_engine else "P_UP"
                
                for sym, data in tracking.items():
                    status_emoji = "🔄" if data['status'] in ('waiting_drop', 'tracking_lwm') else "🛑"
                    pup_value = data.get('last_pup', 0)
                    st.markdown(
                        f"<div style='font-size:12px; padding:2px 0;'>"
                        f"<b>{sym}</b>: {status_emoji} {data['status']} | "
                        f"LWM: {data.get('lwm', 0):.4f} | {score_label}: {pup_value:.2f}"
                        f"</div>",
                        unsafe_allow_html=True
                    )

    # ✅ v30 YENİ: Cooldown Ayarı
    st.markdown("---")
    st.markdown("##### ⏱️ İşlem Cooldown")
    cooldown_seconds_default = _INITIAL_CONFIG.get("cooldown_seconds", 60)
    cooldown_seconds = st.slider(
        "İşlem Sonrası Bekleme (Saniye)", 30, 300, cooldown_seconds_default, 30,
        key="cooldown_seconds",
        help="Aynı sembolde işlem sonrası bu süre bekler (spam önleme)"
    )
    st.caption(f"💡 Aynı sembolde art arda işlem yapmayı önler. Mevcut: {cooldown_seconds} saniye")

    # ✅ v53.49: Kayıp Bazlı Dinamik Cooldown
    st.markdown("---")
    st.markdown("##### 🛡️ Kayıp Bazlı Dinamik Cooldown")
    
    loss_cooldown_enabled = st.checkbox(
        "Kayıp Sonrası Ekstra Cooldown",
        value=_INITIAL_CONFIG.get("loss_cooldown_enabled", True),
        key="loss_cooldown_enabled",
        help="Kayıp büyüklüğüne göre o sembolde ekstra bekleme süresi uygular"
    )
    
    if loss_cooldown_enabled:
        col_lc1, col_lc2 = st.columns(2)
        with col_lc1:
            loss_cd_small_threshold = st.number_input(
                "Küçük Kayıp Eşiği (%)", 
                min_value=0.1, max_value=2.0, 
                value=float(_INITIAL_CONFIG.get("loss_cd_small_threshold", 0.5)),
                step=0.1, key="loss_cd_small_threshold",
                help="Bu değerin altındaki kayıplar 'küçük' sayılır"
            )
            loss_cd_large_threshold = st.number_input(
                "Büyük Kayıp Eşiği (%)", 
                min_value=0.5, max_value=5.0, 
                value=float(_INITIAL_CONFIG.get("loss_cd_large_threshold", 1.0)),
                step=0.1, key="loss_cd_large_threshold",
                help="Bu değerin üstündeki kayıplar 'büyük' sayılır"
            )
        with col_lc2:
            loss_cd_small_sec = st.number_input(
                "Küçük Kayıp Cooldown (sn)", 
                min_value=60, max_value=1800, 
                value=int(_INITIAL_CONFIG.get("loss_cd_small_sec", 300)),
                step=60, key="loss_cd_small_sec",
                help="Küçük kayıp sonrası bekleme süresi"
            )
            loss_cd_medium_sec = st.number_input(
                "Orta Kayıp Cooldown (sn)", 
                min_value=60, max_value=1800, 
                value=int(_INITIAL_CONFIG.get("loss_cd_medium_sec", 600)),
                step=60, key="loss_cd_medium_sec",
                help="Orta kayıp sonrası bekleme süresi"
            )
            loss_cd_large_sec = st.number_input(
                "Büyük Kayıp Cooldown (sn)", 
                min_value=60, max_value=3600, 
                value=int(_INITIAL_CONFIG.get("loss_cd_large_sec", 900)),
                step=60, key="loss_cd_large_sec",
                help="Büyük kayıp sonrası bekleme süresi"
            )
        
        st.caption(f"📊 Küçük: <{loss_cd_small_threshold}% → {loss_cd_small_sec}s | "
                   f"Orta: {loss_cd_small_threshold}-{loss_cd_large_threshold}% → {loss_cd_medium_sec}s | "
                   f"Büyük: >{loss_cd_large_threshold}% → {loss_cd_large_sec}s")

    st.subheader("Uygulama Ayarları")
    
    # YENİ BUTON
    if st.button("Tüm Ayarları Kaydet (config.json)", type="primary"):
        try:
            # config_to_save'i oluşturan sözlüğü sync_settings_to_global'dan kopyalayın
            config_to_save = {
                "api_key_input": st.session_state.get("api_key_input"),
                "secret_input": st.session_state.get("secret_input"),
                "exchange": st.session_state.get("exchange"),
                "enable_telegram_checkbox": st.session_state.get("enable_telegram_checkbox", False),
                "telegram_token_input": st.session_state.get("telegram_token_input"),
                "telegram_chat_id_input": st.session_state.get("telegram_chat_id_input"),
                "webhook_url": st.session_state.get("webhook_url"),
                "enable_sl_tp": st.session_state.get("enable_sl_tp", False),
                "sl_tp_mode_radio": st.session_state.get("sl_tp_mode_radio", "Sabit SL/TP"),
                "sl_pct": st.session_state.get("sl_pct", 0.03),
                "tp_pct": st.session_state.get("tp_pct", 3.0),
                "trade_amount_type": st.session_state.get("trade_amount_type", "Sabit Miktar"),
                "trade_amount_pct": st.session_state.get("trade_amount_pct", 10.0),
                "trade_amount_fixed": st.session_state.get("trade_amount_fixed", 50.0),
                "slip_block_thr_pct": st.session_state.get("slip_block_thr_pct", 0.5),
                "use_ws": st.session_state.get("use_ws", True),
                "enable_scanner": st.session_state.get("enable_scanner", False),
                "scanner_quote": st.session_state.get("scanner_quote", "TRY"),
                "scanner_top_n": st.session_state.get("scanner_top_n", 7),
                "scanner_min_vol": st.session_state.get("scanner_min_vol", 500000),
                "scanner_interval_min": st.session_state.get("scanner_interval_min", 30),
                "refresh_interval_sec": st.session_state.get("refresh_interval_sec", 10),
                "use_ai": st.session_state.get("use_ai", True),
                "ai_mode": st.session_state.get("ai_mode", "ZigZag + AI onay"),
                # ✅ v8 YENİ: Score Engine eşikleri
                "score_enter": st.session_state.get("score_enter", 60),
                "score_exit": st.session_state.get("score_exit", 60),
                "score_hold": st.session_state.get("score_hold", 55),
                "score_panic": st.session_state.get("score_panic", 25),
                "ai_train_mode": st.session_state.get("ai_train_mode", "Riskli (300 Bar)"),
                "ai_prob_thr": st.session_state.get("ai_prob_thr", 0.60),
                "ai_thr_mode": st.session_state.get("ai_thr_mode", "Otomatik (ADX/EMA/ATR)"),
                "ai_buy_thr": st.session_state.get("ai_buy_thr", 0.80),
                "ai_sell_thr": st.session_state.get("ai_sell_thr", 0.70),
                "ai_train_bars": st.session_state.get("ai_train_bars", 8000),
                "ai_intrabar": st.session_state.get("ai_intrabar", False),  # ✅ v10.18
                "regime_filter": st.session_state.get("regime_filter", False),  # ✅ v4
                "adx_threshold": st.session_state.get("adx_threshold", 25),  # ✅ v12
                "low_adx_block": st.session_state.get("low_adx_block", False),  # ✅ v32 YENİ
                "macd_rising_filter": st.session_state.get("macd_rising_filter", True),  # ✅ v76.1: default AÇIK
                "momentum_filter_enabled": st.session_state.get("momentum_filter_enabled", True),  # ✅ v75: AÇIK
                "mtf_filter": st.session_state.get("mtf_filter", False),  # ✅ v12.1
                "mtf_ema_period": st.session_state.get("mtf_ema_period", 200),  # ✅ v12.1
                "watchlist": st.session_state.get("watchlist", ["BTCTRY", "ETHUSDT", "SOLUSDT"]),
                # ✅ v10.52: LWM Re-entry ayarları - v75 OPTİMİZE
                "lwm_enabled": st.session_state.get("lwm_enabled_checkbox", True),  # ✅ v75: True
                "lwm_sell_enabled": st.session_state.get("lwm_sell_enabled_checkbox", True),  # ✅ v75: True
                "lwm_reentry_thr": st.session_state.get("lwm_reentry_thr", 0.7),  # ✅ v75: 0.7
                "lwm_min_drop": st.session_state.get("lwm_min_drop", 0.5),  # ✅ v75: 0.5
                "lwm_ai_min": st.session_state.get("lwm_ai_min", 0.20),  # ✅ v75: 0.20
                "lwm_max_reentry": st.session_state.get("lwm_max_reentry", 15),  # ✅ v75: 15
                "lwm_max_upside": st.session_state.get("lwm_max_upside", 3.0),  # ✅ v75: 3.0
                "lwm_use_filters": st.session_state.get("lwm_use_filters", False),  # ✅ v75: False
                # ✅ v53.67 YENİ: LWM Leading Gösterge Filtreleri
                "lwm_bullish_div_filter": st.session_state.get("lwm_bullish_div_filter", False),
                "lwm_buy_pressure_filter": st.session_state.get("lwm_buy_pressure_filter", False),
                "lwm_bullish_stm_filter": st.session_state.get("lwm_bullish_stm_filter", False),
                "lwm_bullish_candle_filter": st.session_state.get("lwm_bullish_candle_filter", False),
                # ✅ v95 YENİ: UI BUY Sinyali Filtresi
                "lwm_ui_buy_signal_filter": st.session_state.get("lwm_ui_buy_signal_filter", True),  # Default AÇIK
                # ✅ v30 YENİ: Cooldown
                "cooldown_seconds": st.session_state.get("cooldown_seconds", 60),
                # ✅ v53.49 YENİ: Kayıp Bazlı Dinamik Cooldown
                "loss_cooldown_enabled": st.session_state.get("loss_cooldown_enabled", True),
                "loss_cd_small_threshold": st.session_state.get("loss_cd_small_threshold", 0.5),
                "loss_cd_large_threshold": st.session_state.get("loss_cd_large_threshold", 1.0),
                "loss_cd_small_sec": st.session_state.get("loss_cd_small_sec", 300),
                "loss_cd_medium_sec": st.session_state.get("loss_cd_medium_sec", 600),
                "loss_cd_large_sec": st.session_state.get("loss_cd_large_sec", 900),
                # ✅ v8 YENİ: Akıllı Preset ve Override
                "smart_preset_enabled": st.session_state.get("smart_preset_enabled", True),
                "coin_sltp_overrides": st.session_state.get("coin_sltp_overrides", {}),
                # ✅ v8 FIX: Eksik config kayıtları eklendi
                "atr_sl_enabled": st.session_state.get("atr_sl_enabled", False),
                "atr_sl_mult": st.session_state.get("atr_sl_mult", 3.5),
                "atr_tp_mult": st.session_state.get("atr_tp_mult", 3.0),
                "smc_filter": st.session_state.get("smc_filter", False),
                "smc_min_strength": st.session_state.get("smc_min_strength", 1),
                "confluence_enabled": st.session_state.get("confluence_enabled", True),
                "min_buy_score": st.session_state.get("min_buy_score", 70),
                "min_sell_score": st.session_state.get("min_sell_score", 50),
                "sentiment_filter": st.session_state.get("sentiment_filter", False),
                # ✅ v17 YENİ: Smart Exit (Akıllı Çıkış) parametreleri
                "smart_exit_enabled": st.session_state.get("smart_exit_enabled", False),
                "smart_exit_auto": st.session_state.get("smart_exit_auto", False),
                "rsi_climax": st.session_state.get("rsi_climax", 85),
                "rsi_danger": st.session_state.get("rsi_danger", 80),
                "rsi_warning": st.session_state.get("rsi_warning", 70),
                "bb_exit_pct": st.session_state.get("bb_exit_pct", 2.0),
                "volume_climax_mult": st.session_state.get("volume_climax_mult", 3.0),
                "volume_climax_auto": st.session_state.get("volume_climax_auto", False),
                # ✅ v91 YENİ: FLAG_EXIT
                "flag_exit_enabled": st.session_state.get("flag_exit_enabled", False),
                # ✅ v17 YENİ: Skor Motoru Ayarları
                "include_open_candle": st.session_state.get("include_open_candle", True),
                "rsi_method": st.session_state.get("rsi_method", "sma"),
                "score_w_4h": st.session_state.get("score_w_4h", 0.35),
                "score_w_1h": st.session_state.get("score_w_1h", 0.35),
                "score_w_15m": st.session_state.get("score_w_15m", 0.30),
                # ✅ v29 YENİ: ENTER/EXIT RSI Koşulları (15m eklendi)
                "enter_rsi_15m_min": st.session_state.get("enter_rsi_15m_min", 40),
                "enter_rsi_1h_min": st.session_state.get("enter_rsi_1h_min", 65),
                "enter_rsi_4h_min": st.session_state.get("enter_rsi_4h_min", 45),
                "exit_rsi_15m_max": st.session_state.get("exit_rsi_15m_max", 75),
                "exit_rsi_1h_max": st.session_state.get("exit_rsi_1h_max", 65),
                # ✅ v17 YENİ: Smart Position Sizing ve Kill-Switch
                "smart_sizing_enabled": st.session_state.get("smart_sizing_enabled", False),
                "kill_switch_enabled": st.session_state.get("kill_switch_enabled", False),
                "base_risk_pct": st.session_state.get("base_risk_pct", 2.0),
                "ks_max_consecutive_loss": st.session_state.get("ks_max_consecutive_loss", 5),
                "ks_pause_duration": st.session_state.get("ks_pause_duration", 60),
            }
            _save_config(config_to_save)
            st.success("Ayarlar config.json'a kaydedildi!")
        except Exception as e:
            st.error(f"Ayarlar kaydedilemedi: {e}")
            
    refresh_interval_sec_default = _INITIAL_CONFIG.get("refresh_interval_sec", 10)
    # ✅ v17: Minimum 3 saniye (API rate limit ve CPU güvenliği için)
    refresh_interval_sec = st.slider("Min Sinyal Kontrol Sıklığı (Saniye)", 3, 60, refresh_interval_sec_default, key="refresh_interval_sec")
    
    # ✅ v17: Uyarı mesajı
    if refresh_interval_sec <= 5:
        st.caption(f"⚡ Veriler **{refresh_interval_sec} saniyede bir** yenilenir. (SL/TP WebSocket'te anlık çalışıyor)")
    else:
        st.caption(f"Veriler minimum **{refresh_interval_sec} saniyede bir** yenilenir.")

# ✅ v10.18: Eski cache entry'lerini temizle (MAX_AGE kontrolü)
_cleanup_old_cache_entries()

sync_settings_to_global()

if st.session_state.get("enable_scanner", False):
    now = time.time()
    with _global_status_lock:
        last_scan = _GLOBAL_DATA_STORE["status"].get('last_scan_time', 0)

    interval_sec = st.session_state.get("scanner_interval_min", 30) * 60
    time_since_last = now - last_scan
    time_until_next = interval_sec - time_since_last
    
    if (now - last_scan) > interval_sec:
        st.info(f"Piyasa taranıyor (Her {st.session_state.get('scanner_interval_min')} dakikada bir)...")
        quote = st.session_state.get("scanner_quote", "TRY"); top_n = st.session_state.get("scanner_top_n", 7)
        min_vol = st.session_state.get("scanner_min_vol", 500000)
        scan_mode = st.session_state.get("scanner_mode", "Dengeli")
        new_watchlist = fetch_top_movers(exchange, quote, top_n, float(min_vol), scan_mode)

        with _global_status_lock:
            _GLOBAL_DATA_STORE["status"]['last_scan_time'] = now

        if new_watchlist:
            # ✅ FIX #13: BLIND SPOT PROTECTION - Açık pozisyonları watchlist'te koru
            # Problem: Tarayıcı listeyi yenilediğinde açık pozisyondaki coinler düşebilir
            # Bu durumda AI o coinleri analiz etmeyi bırakır = "Kör Nokta"
            # Çözüm: Açık pozisyonları her zaman watchlist'e zorla ekle
            
            # 1. Adım: Elimizdeki açık pozisyonları bul (DB'den - RAM senkron olmayabilir!)
            current_open_symbols = []
            
            # v10.12 FIX: RAM yerine DB'den oku (RAM boş olabilir, DB master)
            try:
                with get_db_conn() as conn:
                    c = conn.cursor()
                    c.execute("SELECT symbol FROM positions WHERE status NOT IN ('CLOSED', 'FAILED_CLOSE')")
                    for row in c.fetchall():
                        current_open_symbols.append(row['symbol'])
            except Exception as e:
                _append_log_txt(f"⚠️ BLIND SPOT DB okuma hatası: {e}")
                # Fallback: RAM'den oku
                with _global_positions_lock:
                    for sym, pos in _GLOBAL_DATA_STORE["positions"].items():
                        if pos.get("status", "OPEN") not in ("CLOSED", "FAILED_CLOSE"):
                            current_open_symbols.append(sym)
            
            # 2. Adım: Bu coinler yeni listede yoksa, zorla ekle
            protected_count = 0
            for sym in current_open_symbols:
                if sym not in new_watchlist:
                    new_watchlist.append(sym)
                    protected_count += 1
                    _append_log_txt(f"🛡️ KORUMA: {sym} popüler listeden düştü ama açık pozisyon olduğu için listeye geri eklendi.")
            
            if protected_count > 0:
                _append_log_txt(f"🛡️ BLIND SPOT KORUMASI: {protected_count} açık pozisyon watchlist'e zorla eklendi.")
            
            # ✅ FIX #1: ATOMIC WATCHLIST UPDATE - Use GLOBAL as single source of truth
            with _global_settings_lock:
                # Read current watchlist from MASTER source (GLOBAL)
                current_watchlist = _GLOBAL_DATA_STORE.get("settings", {}).get("watchlist", [])
                current_watchlist_sorted = sorted(current_watchlist)
                new_watchlist_sorted = sorted(new_watchlist)
                
                if current_watchlist_sorted != new_watchlist_sorted:
                    # Write to MASTER source FIRST (atomic operation)
                    if "settings" not in _GLOBAL_DATA_STORE:
                        _GLOBAL_DATA_STORE["settings"] = {}
                    _GLOBAL_DATA_STORE["settings"]["watchlist"] = new_watchlist
                    
                    _append_log_txt(f"TARAYICI: Watchlist güncellendi. YENİ: {new_watchlist}")
                    
                    # Sync to UI (secondary, non-critical)
                    st.session_state["watchlist"] = new_watchlist
                    st.session_state["last_scan_results"] = new_watchlist
                    
                    # Cooldown check (still needed for infinite loop prevention)
                    with _global_status_lock:
                        last_watchlist_update = _GLOBAL_DATA_STORE["status"].get("last_watchlist_update_time", 0)
                    
                    current_time = time.time()
                    cooldown_period = 60  # 60 seconds cooldown
                    
                    if current_time - last_watchlist_update > cooldown_period:
                        # Update global store timestamp (persists!)
                        with _global_status_lock:
                            _GLOBAL_DATA_STORE["status"]["last_watchlist_update_time"] = current_time
                        
                        st.success(f"Watchlist güncellendi: {', '.join(new_watchlist)}")
                        
                        # ✅ FIX #4: Delay before rerun - give background tasks time to complete
                        time.sleep(0.5)  # 500ms grace period for WS/threads
                        _rerun()
                    else:
                        # Too soon, just update silently (NO RERUN!)
                        remaining = int(cooldown_period - (current_time - last_watchlist_update))
                        _append_log_txt(f"TARAYICI: Güncelleme çok sık, rerun atlandı (cooldown: {remaining}s kaldı)")
                        st.info(f"Watchlist güncellendi (yeni tarama {remaining}s sonra)")
                else:
                    _append_log_txt(f"TARAYICI: Watchlist aynı, güncelleme gerekmedi. ({new_watchlist})")
                    st.session_state["last_scan_results"] = new_watchlist
        else:
            st.warning(f"TARAYICI: {quote} (Min Hacim: {min_vol}) için sembol bulunamadı. Watchlist güncellenmedi.")
    else:
        # ✅ v10.18: Kalan süreyi göster
        mins_left = int(time_until_next // 60)
        secs_left = int(time_until_next % 60)
        st.caption(f"⏱️ Sonraki tarama: {mins_left}dk {secs_left}sn sonra")


st.subheader("Watchlist")
if st.session_state.get("enable_scanner", False):
    st.info("Piyasa tarayıcı aktif. Watchlist otomatik olarak yönetiliyor.")
    if st.session_state.get("last_scan_results"):
        st.caption(f"Son Taramada Bulunanlar: {', '.join(st.session_state['last_scan_results'])}")
else:
    new_symbol = st.text_input("Yeni Sembol Ekle (örn: BTCUSDT, AXLTRY)", key="new_symbol_input")
    if st.button("Ekle"):
        if new_symbol:
            # ✅ FIX #1b: ATOMIC ADD - Use GLOBAL as single source of truth
            with _global_settings_lock:
                current_watchlist = _GLOBAL_DATA_STORE.get("settings", {}).get("watchlist", [])
                
                if new_symbol.upper() not in current_watchlist:
                    # Write to MASTER source FIRST
                    current_watchlist.append(new_symbol.upper())
                    
                    if "settings" not in _GLOBAL_DATA_STORE:
                        _GLOBAL_DATA_STORE["settings"] = {}
                    _GLOBAL_DATA_STORE["settings"]["watchlist"] = current_watchlist
                    
                    # Sync to UI (secondary)
                    st.session_state["watchlist"] = current_watchlist.copy()
                    
                    st.success(f"{new_symbol.upper()} listeye eklendi.")
                    time.sleep(0.2)  # Small delay for data propagation
                    _rerun()

cols = st.columns(len(st.session_state["watchlist"]) + 1); i = 0
if "watchlist" not in st.session_state: st.session_state["watchlist"] = []
for symbol in st.session_state["watchlist"]:
    if not st.session_state.get("enable_scanner", False):
        if cols[i].button(f"🗑️ {symbol}", key=f"del_{symbol}"):
            # ✅ FIX #1c: ATOMIC REMOVE - Use GLOBAL as single source of truth
            with _global_settings_lock:
                current_watchlist = _GLOBAL_DATA_STORE.get("settings", {}).get("watchlist", [])
                
                if symbol in current_watchlist:
                    # Write to MASTER source FIRST
                    current_watchlist.remove(symbol)
                    
                    if "settings" not in _GLOBAL_DATA_STORE:
                        _GLOBAL_DATA_STORE["settings"] = {}
                    _GLOBAL_DATA_STORE["settings"]["watchlist"] = current_watchlist
                    
                    # Sync to UI (secondary)
                    st.session_state["watchlist"] = current_watchlist.copy()
            
            # Clean up position data
            with _global_positions_lock:
                _GLOBAL_DATA_STORE["positions"].pop(symbol, None)
            
            time.sleep(0.2)  # Small delay for data propagation
            _rerun()
    else:
        cols[i].button(f"⚡ {symbol}", key=f"scan_{symbol}", disabled=True)
    i += 1
cols[-1].empty()


if st.session_state["watchlist"]:

    watchlist_symbols = set(st.session_state["watchlist"])
    
    # v10.12 FIX: RAM yerine DB'den oku (RAM boş olabilir, DB master)
    open_position_symbols = set()
    try:
        with get_db_conn() as conn:
            c = conn.cursor()
            c.execute("SELECT symbol FROM positions WHERE status NOT IN ('CLOSED', 'FAILED_CLOSE')")
            for row in c.fetchall():
                open_position_symbols.add(row['symbol'])
    except Exception as e:
        # Fallback: RAM'den oku
        with _global_positions_lock:
            open_position_symbols = set(_GLOBAL_DATA_STORE["positions"].keys())
        
    symbols_to_fetch = watchlist_symbols.union(open_position_symbols)
    symbols_to_fetch = list(symbols_to_fetch)
    
    use_websocket = st.session_state.get("use_ws", True)
    current_ws_key = f"{exchange}-{int_str}-{','.join(sorted(symbols_to_fetch))}"
    
    if use_websocket:
        with _global_status_lock:
            ws_is_connected_now = _GLOBAL_DATA_STORE["status"]["ws_connected"]
        
        # ✅ v44 FIX: İlk başlatma veya key değişikliği
        is_first_start = st.session_state.get('last_ws_key') is None
        key_changed = st.session_state.get('last_ws_key') != current_ws_key
        
        if is_first_start or key_changed:
            # ✅ v50 FIX: GLOBAL debounce kontrolü (tab'lar arası + rerun'lar arası paylaşılır)
            global_last_start = _WS_WATCHDOG.get("last_start_time", 0)
            time_since_global = time.time() - global_last_start
            
            # İlk başlatma veya 30 saniye geçtiyse veya bağlantı yoksa
            should_start = is_first_start or time_since_global >= 30 or not ws_is_connected_now
            
            if should_start:
                # Çift çağrı önleme - tekrar kontrol et (race condition)
                if time.time() - _WS_WATCHDOG.get("last_start_time", 0) >= 30:
                    start_ws_thread(exchange, symbols_to_fetch, int_str)
                    st.session_state['last_ws_key'] = current_ws_key
    else:
        if st.session_state.get('ws_thread') is not None:
            _append_log_txt("WS: Kullanıcı tarafından durduruldu."); stop_ws_completely()
            st.session_state['last_ws_key'] = None

    with _global_status_lock:
        ws_is_connected = _GLOBAL_DATA_STORE["status"]["ws_connected"]

    if use_websocket and not ws_is_connected:
        st.warning("🟡 WebSocket bağlantısı bekleniyor... Fiyatlar REST fallback ile alınabilir. (Anlık SL/TP çalışıyor)")
    elif use_websocket and ws_is_connected:
        st.success("🟢 WebSocket bağlı. Fiyatlar ve SL/TP anlık alınıyor.")

    data_results = {}; last_signals = {}; signal_table_data = []
    ws_fallback_mode = False
    
    symbols_for_analysis = st.session_state["watchlist"]
    
    # ✅ v10.18: Intrabar ayarını al (kline cache TTL için)
    ai_intrabar_for_cache = st.session_state.get("ai_intrabar", False)
    
    # ✅ v10.15: PARALLEL KLINE FETCH - 8sn → ~1-2sn
    kline_results = fetch_klines_parallel(exchange, symbols_to_fetch, int_str, 8000, ai_intrabar_for_cache)
    
    for sym in symbols_to_fetch:
        df_base = kline_results.get(sym)
        if df_base is None:
            _append_log_txt(f"🔴 {sym} için geçmiş (kline) verisi çekilemedi. Atlanıyor.")
            data_results[sym] = (None, None); continue

        live_px = None
        if use_websocket and ws_is_connected:
            with _global_ws_data_lock:
                ws_data = _GLOBAL_DATA_STORE["ws_data"].get(sym)
                
            if ws_data and ws_data.get('live_price'):
                live_px = float(ws_data['live_price'])

        if live_px is None:
            if use_websocket: ws_fallback_mode = True
            live_px = fetch_last_price(exchange, sym)

        data_results[sym] = (df_base, live_px)

    if ws_fallback_mode and use_websocket:
        st.warning("🟡 WS'den canlı fiyat verisi alınamadı, anlık fiyat için REST API kullanıldı (Fallback). (Anlık SL/TP çalışmıyor!)")

    with _global_positions_lock:
        has_open_positions = len(_GLOBAL_DATA_STORE["positions"]) > 0

    if not use_websocket:
        dynamic_refresh_sec = 4 if has_open_positions else st.session_state.get("refresh_interval_sec", 10)
        st.caption(f"WS kapalı. SL/TP kontrolü yavaş UI döngüsü ({dynamic_refresh_sec}sn) ile yapılıyor.")
        check_positions_for_sl_tp_REST(data_results)
    
    # NOT: Otomatik trade kontrolü UI döngüsünde yapılıyor (yedek dosya yöntemi)

    # ✅ v93 YENİ: Bar Sync Mode - Backtest uyumlu trading
    bar_sync_mode = st.session_state.get("bar_sync_mode", False)
    bar_sync_ready = True  # Default: her zaman hazır
    
    if bar_sync_mode:
        import datetime
        current_second = datetime.datetime.now().second
        # Bar kapandıktan sonra (:00) + 2sn API güncelleme + hesaplama süresi
        # :02-:17 arası trade yapılabilir (15 saniyelik pencere)
        bar_sync_ready = 2 <= current_second <= 17
        
        # NOT: bar_sync_ready=False ise auto_trade çalışmaz (aşağıda kontrol var)

    # ✅ v51 HIZ OPT: Settings'i döngü dışında bir kez oku (lock her sembol için alınmasın)
    with _global_settings_lock:
        bot_settings_snapshot = _GLOBAL_DATA_STORE.get("settings", {}).copy()
    ai_buy_thr_default = float(st.session_state.get("ai_buy_thr") or bot_settings_snapshot.get("ai_buy_thr", 0.80))
    ai_sell_thr_default = float(st.session_state.get("ai_sell_thr") or bot_settings_snapshot.get("ai_sell_thr", 0.70))

    for symbol in symbols_for_analysis: 
        if symbol not in data_results or data_results[symbol][0] is None:
            continue
            
        # ✅ v51 HIZ OPT: Default değerleri kullan (lock yok)
        ai_buy_thr = ai_buy_thr_default
        ai_sell_thr = ai_sell_thr_default

        df_base, live_price = data_results.get(symbol)
        
        if live_price is None or live_price <= 0:
            st.warning(f"🟡 {symbol} için canlı fiyat çekilemedi. Grafik çizilemez."); continue

        df_live = patch_last_bar_with_live(df_base.copy(), live_price)
        df_live = zigzag_signals(df_live, depth=depth, deviation_pct=deviation, backstep=backstep, instant_confirm=True)

        if use_ai:
            # ✅ v53 FIX: Score Engine modunda XGBoost çalıştırma (gereksiz işlem)
            # Score Engine kendi MTF skor motorunu kullanır
            if ai_mode == "Score Engine (MTF)":
                # XGBoost atla, varsayılan değerler kullan
                df_live["AI_P_UP"] = 0.5
                df_live["AI_Buy"] = False
                df_live["AI_Sell"] = False
                market_regime = detect_market_regime(df_live) if len(df_live) > 50 else "range"
            else:
                # XGBoost tabanlı modlar (AI-only, ZigZag+AI)
                ai_train_mode = st.session_state.get("ai_train_mode", "Riskli (300 Bar)")
                
                # ✅ v10.18: Intrabar AI seçeneği
                ai_intrabar = st.session_state.get("ai_intrabar", False)
                
                # ✅ v4: Otomatik modda train_bars bar aralığına göre belirlenir
                ai_thr_mode = st.session_state.get("ai_thr_mode", "Otomatik (ADX/EMA/ATR)")
                if str(ai_thr_mode).startswith("Otomatik"):
                    _, _, ai_train_bars = get_interval_thresholds(int_str, "range")  # Rejim henüz bilinmiyor
                else:
                    ai_train_bars = st.session_state.get("ai_train_bars", 8000)
                
                # ai_predict_for fonksiyonu, 'Otomatik' mod seçiliyse bu değişkenleri
                # (ai_buy_thr, ai_sell_thr) kendisi güncelleyecektir.
                p_up, ai_buy, ai_sell, ai_buy_thr, ai_sell_thr, market_regime = ai_predict_for(
                    symbol, int_str, df_base, 
                    ai_train_bars, 0.60, # 0.60 artık kullanılmıyor, fonksiyon içinden alınıyor
                    ai_train_mode,
                    intrabar=ai_intrabar  # ✅ v10.18: Intrabar seçeneği
                )
                
                df_live["AI_P_UP"] = p_up.reindex(df_live.index, method='ffill').fillna(0.5)
                df_live["AI_Buy"] = ai_buy.reindex(df_live.index, method='ffill').fillna(False)
                df_live["AI_Sell"] = ai_sell.reindex(df_live.index, method='ffill').fillna(False)
        else:
            df_live["AI_P_UP"] = 0.5; df_live["AI_Buy"] = False; df_live["AI_Sell"] = False
            market_regime = "-"
            # ai_buy_thr = 0.60 # Bu satır artık gereksiz, varsayılanlar yukarıda ayarlandı.
        
        # ✅ v10.37 FIX: Hesaplanan eşikleri fused_signal'a geç (Otomatik mod uyumluluğu)
        # ✅ v12: symbol parametresi eklendi
        # ✅ v53: exchange parametresi eklendi (Score Engine için)
        final_sig, final_idx = fused_signal(df_live, use_ai, ai_mode, 
                                            calculated_buy_thr=ai_buy_thr, 
                                            calculated_sell_thr=ai_sell_thr,
                                            symbol=symbol,
                                            exchange=exchange)
        
        # ═══════════════════════════════════════════════════════════════════════════
        # ✅ v31 YENİ: CONFLUENCE SCORING SİSTEMİ
        # ═══════════════════════════════════════════════════════════════════════════
        confluence_enabled = st.session_state.get("confluence_enabled", True)
        confluence_score_result = None
        confluence_size_mult = 1.0
        
        # ✅ v53 FIX: Score Engine modunda Confluence otomatik kapalı
        # Score Engine kendi MTF skorunu kullanır, Confluence çakışma yaratır
        ai_mode_current = st.session_state.get("ai_mode", "Score Engine (MTF)")
        if ai_mode_current == "Score Engine (MTF)":
            confluence_enabled = False
        
        # ✅ v51 FIX: Skor HER ZAMAN hesaplansın (sinyal olmasa bile tabloda gösterilsin)
        if confluence_enabled:
            # Son bar'ın p_up değerini al
            last_p_up_for_score = df_live["AI_P_UP"].iloc[-1] if use_ai and len(df_live) > 0 else 0.5
            
            # Sinyal yoksa P_UP'a göre varsayılan yön belirle (sadece skor gösterimi için)
            score_direction = final_sig
            if score_direction is None:
                score_direction = "BUY" if last_p_up_for_score >= 0.5 else "SELL"
            
            # Mevcut açık pozisyon var mı kontrol et
            current_position = get_position_copy(symbol)
            is_exit_signal = (final_sig == "SELL" and current_position and current_position.get("side") == "LONG")
            
            # EXIT sinyallerini scoring'den muaf tut, ama skor yine de hesaplansın
            if not is_exit_signal:
                
                # Scoring ayarlarını hazırla
                # ✅ v51 FIX: Interval dönüşümü - "5dk" → "5m" formatına çevir
                _interval_map = {"1dk":"1m","5dk":"5m","15dk":"15m","1s":"1h","4s":"4h","1g":"1d"}
                _current_interval_raw = st.session_state.get("interval_select", "15dk")
                _current_interval_code = _interval_map.get(_current_interval_raw, "15m")
                
                scoring_settings = {
                    "mtf_filter": st.session_state.get("mtf_filter", False),
                    "smc_filter": st.session_state.get("smc_filter", False),
                    "sentiment_filter": st.session_state.get("sentiment_filter", False),
                    "regime_filter": st.session_state.get("regime_filter", False),
                    "low_adx_block": st.session_state.get("low_adx_block", False),  # ✅ v32 YENİ
                    "macd_rising_filter": st.session_state.get("macd_rising_filter", True),  # ✅ v76.1: default AÇIK
                    "adx_threshold": st.session_state.get("adx_threshold", 25),  # ✅ v32 YENİ
                    "use_regime_scoring": True,  # Scoring'de regime her zaman değerlendirilir
                    "smc_min_strength": st.session_state.get("smc_min_strength", 1),
                    "min_buy_score": st.session_state.get("min_buy_score", 70),
                    "min_sell_score": st.session_state.get("min_sell_score", 50),
                    "current_interval": _current_interval_code,  # ✅ v51 FIX: Dönüştürülmüş kod
                    "mtf_ema_period": st.session_state.get("mtf_ema_period", 200),
                    # ✅ v95.4: Yeni dinamik parametreler (eskiden hardcoded)
                    "entry_offset": st.session_state.get("entry_offset", 10),
                    "strong_entry_threshold": st.session_state.get("strong_entry_threshold", 90),
                    "size_mult_strong": st.session_state.get("size_mult_strong", 1.5),
                    "size_mult_entry": st.session_state.get("size_mult_entry", 1.0),
                    "size_mult_weak": st.session_state.get("size_mult_weak", 0.7),
                }
                
                # Confluence score hesapla
                confluence_score_result = calculate_confluence_score(
                    signal=score_direction,  # ✅ v51 FIX: Sinyal yoksa P_UP yönüne göre hesapla
                    ai_p_up=float(last_p_up_for_score),
                    df=df_live,
                    symbol=symbol,
                    settings=scoring_settings
                )
                
                score = confluence_score_result["score"]
                action = confluence_score_result["action"]
                reasons = confluence_score_result["reasons"]
                confluence_size_mult = confluence_score_result["size_mult"]
                
                # ✅ v52 YENİ: Confidence bilgilerini session_state'e kaydet (UI için)
                confidence_data = confluence_score_result.get("confidence", {})
                breakdown = confluence_score_result.get("breakdown", {})
                st.session_state[f"_confluence_data_{symbol}"] = {
                    "score": score,
                    "action": action,
                    "size_mult": confluence_size_mult,
                    "breakdown": breakdown,
                    "confidence": confidence_data,
                    "timestamp": time.time()
                }
                
                # Karar - sadece gerçek sinyal varsa işlem yap
                if action == "VETO":
                    # ✅ v44 FIX: VETO da her 50'de bir logla
                    if final_sig is not None:  # Gerçek sinyal varsa logla
                        with _global_settings_lock:
                            veto_count = _GLOBAL_DATA_STORE.get("_veto_log_count", 0) + 1
                            _GLOBAL_DATA_STORE["_veto_log_count"] = veto_count
                            if veto_count % 50 == 1:
                                _append_log_txt(f"⛔ CONFLUENCE VETO: {symbol} {final_sig} | {reasons[0]} (#{veto_count})")
                    final_sig = None
                    final_idx = None
                elif action == "HOLD":
                    # ✅ v31 FIX: Her 50 HOLD'da bir log yaz
                    if final_sig is not None:  # Gerçek sinyal varsa logla
                        min_score = scoring_settings["min_buy_score"] if final_sig == "BUY" else scoring_settings["min_sell_score"]
                        with _global_settings_lock:
                            hold_count = _GLOBAL_DATA_STORE.get("_hold_log_count", 0) + 1
                            _GLOBAL_DATA_STORE["_hold_log_count"] = hold_count
                            if hold_count % 50 == 1:  # İlk ve her 50'de bir
                                _append_log_txt(f"⏸️ CONFLUENCE HOLD: {symbol} {final_sig} | Skor: {score}/{min_score} yetersiz (#{hold_count})")
                    final_sig = None
                    final_idx = None
                else:
                    # ENTRY veya STRONG_ENTRY - SADECE gerçek sinyal varsa işlem yap
                    if final_sig is not None:
                        breakdown = confluence_score_result.get("breakdown", {})
                        log_key = f"{symbol}_{final_sig}"  # ✅ v50 FIX: Score'u kaldır, sadece sembol+yön
                        with _global_settings_lock:
                            last_entry_log = _GLOBAL_DATA_STORE.get("_last_entry_log", {})
                            last_log_time = last_entry_log.get(log_key, 0)
                            # Aynı sinyal 60 saniye içinde tekrar loglanmasın
                            if time.time() - last_log_time > 60:
                                _append_log_txt(f"✅ CONFLUENCE {action}: {symbol} {final_sig} | Skor: {score}/100 | Boyut: {confluence_size_mult}x | AI:{breakdown.get('ai',0)} Reg:{breakdown.get('regime',0)} SMC:{breakdown.get('smc',0)} Sent:{breakdown.get('sentiment',0)}")
                                last_entry_log[log_key] = time.time()
                                _GLOBAL_DATA_STORE["_last_entry_log"] = last_entry_log
        
        # ═══════════════════════════════════════════════════════════════════════════
        # ESKİ ŞELALE SİSTEMİ (confluence_enabled=False ise)
        # ═══════════════════════════════════════════════════════════════════════════
        elif not confluence_enabled and final_sig is not None:
            # ✅ v29 FIX: Regime Filter - Sadece BEAR'da BUY engelle, RANGE'de izin ver
            regime_filter_enabled = st.session_state.get("regime_filter", False)
            if regime_filter_enabled and final_sig == "BUY" and market_regime == "bear":
                _append_log_txt(f"🐻 REGIME FILTER: {symbol} BUY sinyali engellendi (Rejim: BEAR)")
                final_sig = None
                final_idx = None
            
            # ✅ v12.1 YENİ: MTF (Multi-Timeframe) Trend Filtresi
            mtf_filter_enabled = st.session_state.get("mtf_filter", False)
            mtf_ema_period = st.session_state.get("mtf_ema_period", 200)
            current_interval = st.session_state.get("interval_select", "15dk")
            interval_map = {"1dk":"1m","5dk":"5m","15dk":"15m","1s":"1h","4s":"4h","1g":"1d"}
            current_interval_code = interval_map.get(current_interval, "15m")
            
            if mtf_filter_enabled and final_sig is not None:
                current_position = get_position_copy(symbol)
                is_exit_signal = (final_sig == "SELL" and current_position and current_position.get("side") == "LONG")
                
                if not is_exit_signal:
                    mtf_approved, mtf_reason = check_mtf_filter(symbol, final_sig, current_interval_code, mtf_ema_period, exchange)
                    if not mtf_approved:
                        _append_log_txt(f"{mtf_reason}")
                        final_sig = None
                        final_idx = None
            
            # ✅ v12.1 YENİ: SMC Filtresi
            smc_filter_enabled = st.session_state.get("smc_filter", False)
            if smc_filter_enabled and final_sig is not None and len(df_live) >= 50:
                current_position = get_position_copy(symbol)
                is_exit_signal = (final_sig == "SELL" and current_position and current_position.get("side") == "LONG")
                
                if not is_exit_signal:
                    # ENTRY sinyalleri için SMC kontrolü (mevcut davranış)
                    smc_min_strength = st.session_state.get("smc_min_strength", 1)
                    smc_result = get_smc_signal(df_live, min_strength=smc_min_strength, symbol=symbol)  # ✅ v51 FIX: lookback=72 varsayılan
                    
                    if smc_result["signal"] is None:
                        if random.randint(1, 100) == 1:  # ✅ v8 FIX: %1 örnekleme - UI donmasını önler
                            _append_log_txt(f"🔷 SMC FILTER: {symbol} {final_sig} engellendi (SMC sinyali yok)")
                        final_sig = None
                        final_idx = None
                    elif smc_result["signal"] != final_sig:
                        if random.randint(1, 100) == 1:  # ✅ v8 FIX: %1 örnekleme - UI donmasını önler
                            _append_log_txt(f"🔷 SMC FILTER: {symbol} {final_sig} engellendi (SMC: {smc_result['signal']})")
                        final_sig = None
                        final_idx = None
                else:
                    # ✅ v28 YENİ: EXIT sinyalleri için ayrı SMC kontrolü
                    smc_exit_filter_val = st.session_state.get("smc_exit_filter", "0 - Kapalı (EXIT'e karışma)")
                    if not str(smc_exit_filter_val).startswith("0"):
                        # ✅ v28 FIX: EXIT için min_strength=1 ile çağır, böylece raw signal alınır
                        # (SMC Min Güç ayarı sadece ENTRY için geçerli, EXIT kendi kontrolünü yapar)
                        smc_result = get_smc_signal(df_live, min_strength=1, symbol=symbol)
                        
                        # Gereken SMC gücü: mod 2 ise strength>=2 gerekli
                        required_strength = 2 if str(smc_exit_filter_val).startswith("2") else 1
                        
                        # Raw signal ve strength kontrolü
                        raw_signal = smc_result.get("signal")  # BUY, SELL veya None
                        raw_strength = smc_result.get("strength", 0)
                        
                        # SELL yönünde sinyal var mı kontrol et (BOS, OB veya Sweep)
                        reasons = smc_result.get("reasons", [])
                        has_bearish_signal = any(r in reasons for r in ["OB_SELL", "BEARISH_BOS", "BEARISH_CHOCH", "SWEEP_SELL"])
                        bos_type = smc_result.get("bos_type", "")
                        is_bearish_bos = bos_type and "BEARISH" in bos_type
                        sweep_type = smc_result.get("sweep_type", "")
                        is_high_sweep = sweep_type == "HIGH_SWEEP"
                        
                        # SELL sinyali: raw_signal=="SELL" VEYA bearish yapılar var
                        is_sell_signal = (raw_signal == "SELL") or has_bearish_signal or is_bearish_bos or is_high_sweep
                        
                        if not is_sell_signal:
                            # SMC SELL onayı yok - EXIT engellendi
                            _append_log_txt(f"🔷 SMC EXIT FILTER: {symbol} EXIT engellendi (SMC: {raw_signal}, reasons: {reasons})")
                            final_sig = None
                            final_idx = None
                        elif raw_strength < required_strength:
                            # SMC SELL var ama güç yetersiz
                            _append_log_txt(f"🔷 SMC EXIT FILTER: {symbol} EXIT engellendi (SMC güç: {raw_strength} < {required_strength})")
                            final_sig = None
                            final_idx = None
                        else:
                            # SMC EXIT onayladı
                            if random.randint(1, 100) == 1:
                                _append_log_txt(f"✅ SMC EXIT FILTER: {symbol} EXIT onaylandı (SMC: {raw_signal}, güç: {raw_strength}, reasons: {reasons})")
            
            # ✅ v12.1 YENİ: Market Sentiment Filtresi
            sentiment_filter_enabled = st.session_state.get("sentiment_filter", False)
            if sentiment_filter_enabled and final_sig is not None and "USDT" in symbol:
                current_position = get_position_copy(symbol)
                is_exit_signal = (final_sig == "SELL" and current_position and current_position.get("side") == "LONG")
                
                if not is_exit_signal:
                    sentiment_data = get_market_sentiment(symbol, exchange)
                    if sentiment_data:
                        sentiment_signal = sentiment_data["signal"]
                        if final_sig == "BUY" and sentiment_signal in ["SELL", "STRONG_SELL"]:
                            _append_log_txt(f"📉 SENTIMENT FILTER: {symbol} BUY engellendi")
                            final_sig = None
                            final_idx = None
                        elif final_sig == "SELL" and sentiment_signal in ["BUY", "STRONG_BUY"]:
                            _append_log_txt(f"📈 SENTIMENT FILTER: {symbol} SELL engellendi")
                            final_sig = None
                            final_idx = None
        
        # ✅ v10.18: TÜM sembolleri tabloya ekle (BUY, SELL, NÖTR)
        # ✅ v12: Regime göstergesi + ADX değeri
        try:
            _, adx_value = detect_market_regime(df_live, return_adx=True)
            adx_display = f"{adx_value:.1f}"
        except:
            adx_display = "-"
        regime_emoji = "🐂" if market_regime == "bull" else ("🐻" if market_regime == "bear" else "📊")
        regime_display = f"{regime_emoji} {adx_display}"
        
        # Son bar'ın p_up değerini al
        last_p_up = df_live["AI_P_UP"].iloc[-1] if use_ai and len(df_live) > 0 else 0.5
        
        # ✅ v9 FIX: P_UP değerini hem session_state hem GLOBAL store'a kaydet
        # Thread'ler session_state'e erişemez, GLOBAL store thread-safe
        st.session_state[f"last_pup_{symbol}"] = float(last_p_up)
        with _global_settings_lock:
            if "pup_values" not in _GLOBAL_DATA_STORE:
                _GLOBAL_DATA_STORE["pup_values"] = {}
            _GLOBAL_DATA_STORE["pup_values"][symbol] = float(last_p_up)
        
        # Sinyal durumunu ve zamanı belirle
        if final_sig:
            signal_display = final_sig  # "BUY" veya "SELL"
            signal_time_tr = final_idx.tz_convert(TR)
            current_time_tr = pd.Timestamp.now(tz=TR)
            age_minutes = int((current_time_tr - signal_time_tr).total_seconds() / 60)
            time_display = f"{signal_time_tr.strftime('%H:%M:%S')} ({age_minutes}dk)"
            
            # ✅ v8 FIX: WebSocket'ten ANLIK fiyat al (kayma azaltma)
            # KLINE'dan değil, WS'den al - böylece ref_px ve live_px aynı kaynaktan gelir
            ws_ref_px = None
            try:
                with _global_ws_data_lock:
                    ws_data = _GLOBAL_DATA_STORE.get("ws_data", {}).get(symbol)
                if ws_data and (time.time() - ws_data.get("last_update_time", 0)) < 60:  # v16: 10→60 sn (UI refresh 60sn)
                    ws_ref_px = D(str(ws_data["live_price"]))
            except:
                pass
            
            if ws_ref_px and ws_ref_px > 0:
                ref_px = ws_ref_px
                # Log sadece %1 örnekleme
                if random.randint(1, 100) == 1:
                    _append_log_txt(f"📡 WS ref_px: {symbol} = {ref_px:.6f}")
            else:
                ref_px = signal_ref_price(df_live, final_idx, final_sig)
                if random.randint(1, 100) == 1:
                    _append_log_txt(f"📊 KLINE ref_px (fallback): {symbol} = {ref_px:.6f}")
        else:
            signal_display = "NÖTR"  # Eşikler arasında
            # ✅ v10.30 FIX: NÖTR durumunda df_live'dan son bar zamanını göster
            if len(df_live) > 0:
                try:
                    last_bar_idx = df_live.index[-1]
                    signal_time_tr = last_bar_idx.tz_convert(TR) if last_bar_idx.tzinfo else last_bar_idx.tz_localize("UTC").tz_convert(TR)
                    time_display = f"{signal_time_tr.strftime('%H:%M:%S')} (son)"
                except:
                    time_display = "-"
            else:
                time_display = "-"
            ref_px = live_price
        
        # ✅ v4: LWM durumu için kontrol
        lwm_status = "-"
        if HAS_LWM_REENTRY:
            try:
                lwm_mgr = get_lwm_manager()
                tracking = lwm_mgr.get_all_tracking()
                # v70: Debug log kaldırıldı (production)
                if symbol in tracking:
                    lwm_data = tracking[symbol]
                    status = lwm_data.get('status', 'unknown')
                    
                    # ✅ v70 FIX: Duruma göre doğru değeri göster
                    if status == 'waiting_drop':
                        # Hedef düşüş fiyatını hesapla ve göster
                        sl_price = lwm_data.get('sl_exit_price', 0)
                        min_drop_pct = lwm_mgr.config.get('min_drop_from_sl_pct', 2.0)
                        target_price = sl_price * (1 - min_drop_pct / 100)
                        lwm_status = f"🔄 waiting_drop ({target_price:.4f})"
                    elif status == 'tracking_lwm':
                        # Mevcut LWM (dip) fiyatını göster
                        lwm_val = lwm_data.get('lwm', 0)
                        lwm_status = f"📉 tracking ({lwm_val:.4f})"
                    elif status == 'ready_reentry':
                        # Re-entry fiyatını göster
                        reentry_price = lwm_data.get('reentry_price', 0)
                        lwm_status = f"🚀 READY ({reentry_price:.4f})"
                    else:
                        lwm_status = f"🔄 {status}"
            except Exception as e:
                if random.randint(1, 100) == 1:
                    _append_log_txt(f"⚠️ LWM display hatası ({symbol}): {e}")
        
        # ✅ v12.1 YENİ: MTF Trend bilgisi (tabloda gösterim için)
        mtf_display = "-"
        try:
            mtf_filter_enabled = st.session_state.get("mtf_filter", False)
            mtf_ema_period = st.session_state.get("mtf_ema_period", 200)
            current_interval = st.session_state.get("interval_select", "15dk")
            interval_map = {"1dk":"1m","5dk":"5m","15dk":"15m","1s":"1h","4s":"4h","1g":"1d"}
            current_interval_code = interval_map.get(current_interval, "15m")
            mtf_interval = get_mtf_timeframe(current_interval_code)
            
            # Her zaman hesapla (filter kapalı olsa bile göster)
            mtf_data = get_mtf_trend(symbol, mtf_interval, mtf_ema_period, exchange)
            if mtf_data and mtf_data.get("ema", 0) > 0:
                trend_emoji = "🟢" if mtf_data["trend"] == "BULL" else "🔴"
                distance = mtf_data.get("distance_pct", 0)
                # Gösterim: 🟢 4h +2.3% veya 🔴 4h -1.5%
                mtf_display = f"{trend_emoji} {mtf_interval} {distance:+.1f}%"
        except Exception as e:
            if random.randint(1, 100) == 1:
                _append_log_txt(f"⚠️ MTF display hatası ({symbol}): {e}")
        
        # ✅ v12.1 YENİ: SMC (Smart Money Concepts) bilgisi
        smc_display = "-"
        try:
            smc_filter_enabled = st.session_state.get("smc_filter", False)
            smc_min_strength = st.session_state.get("smc_min_strength", 1)
            
            # Her zaman hesapla (filter kapalı olsa bile göster)
            if len(df_live) >= 50:  # Yeterli veri varsa
                smc_result = get_smc_signal(df_live, min_strength=1, symbol=symbol)  # ✅ v51 FIX: lookback=72 varsayılan
                
                # ✅ v51 DEBUG: SMC sonucunu logla (her 100'de 1)
                _smc_dbg_cnt = st.session_state.get("_smc_debug_count", 0) + 1
                st.session_state["_smc_debug_count"] = _smc_dbg_cnt
                if _smc_dbg_cnt % 100 == 1:
                    _append_log_txt(f"🔍 SMC DEBUG: {symbol} | strength={smc_result['strength']} | ob={smc_result['ob_zone']} | bos={smc_result['bos_type']} | sweep={smc_result['sweep_type']}")
                
                if smc_result["strength"] > 0:
                    smc_parts = []
                    # Order Block
                    if smc_result["ob_zone"]:
                        ob_emoji = "🟦" if "BUY" in str(smc_result["reasons"]) else "🟧"
                        smc_parts.append(f"{ob_emoji}OB")
                    # BOS
                    if smc_result["bos_type"]:
                        bos_emoji = "🔺" if "BULLISH" in smc_result["bos_type"] else "🔻"
                        smc_parts.append(f"{bos_emoji}BOS")
                    # Sweep
                    if smc_result["sweep_type"]:
                        sw_emoji = "💧⬆️" if "LOW" in smc_result["sweep_type"] else "💧⬇️"
                        smc_parts.append(sw_emoji)
                    
                    if smc_parts:
                        smc_display = " ".join(smc_parts) + f" ({smc_result['strength']}/3)"
                    elif _smc_dbg_cnt % 100 == 1:
                        # ✅ v51 DEBUG: strength > 0 ama parts boş? (her 100'de 1)
                        _append_log_txt(f"⚠️ SMC BUG: {symbol} strength={smc_result['strength']} ama ob/bos/sweep hepsi None!")
        except Exception as e:
            # Her 100'de 1 hata logla
            _smc_err_cnt = st.session_state.get("_smc_err_count", 0) + 1
            st.session_state["_smc_err_count"] = _smc_err_cnt
            if _smc_err_cnt % 100 == 1:
                _append_log_txt(f"❌ SMC DISPLAY HATA: {symbol} - {e}")
        
        # ✅ v12.1 YENİ: Market Sentiment bilgisi (Funding/OI/Orderbook)
        sentiment_display = "-"
        try:
            sentiment_filter_enabled = st.session_state.get("sentiment_filter", False)
            exchange = st.session_state.get("exchange", "Binance")
            
            # Her zaman hesapla (filter kapalı olsa bile göster - ama sadece USDT çiftleri için)
            if "USDT" in symbol:
                sentiment_data = get_market_sentiment(symbol, exchange)
                
                if sentiment_data and sentiment_data["sentiment_score"] != 0:
                    score = sentiment_data["sentiment_score"]
                    
                    # Emoji + Skor
                    if score >= 50:
                        sent_emoji = "🟢🟢"  # Strong Buy
                    elif score >= 20:
                        sent_emoji = "🟢"    # Buy
                    elif score <= -50:
                        sent_emoji = "🔴🔴"  # Strong Sell
                    elif score <= -20:
                        sent_emoji = "🔴"    # Sell
                    else:
                        sent_emoji = "⚪"    # Neutral
                    
                    sentiment_display = f"{sent_emoji}{score:+d}"
        except Exception as e:
            if random.randint(1, 100) == 1:
                _append_log_txt(f"⚠️ Sentiment display hatası ({symbol}): {e}")
        
        # ✅ v51 FIX: ATR SL hesaplamasını display'den ÖNCE yap (anında görünsün)
        atr_sl_display = "-"
        atr_sl_enabled_for_display = st.session_state.get("atr_sl_enabled", False)
        vol_sizing_enabled = st.session_state.get("vol_sizing_enabled", False)
        
        if atr_sl_enabled_for_display or vol_sizing_enabled:
            try:
                # ✅ v16 FIX: Coin bazlı preset çarpanlarını kullan (cache için de)
                bot_settings_for_sltp = {
                    "smart_preset_enabled": st.session_state.get("smart_preset_enabled", True),
                    "coin_sltp_overrides": st.session_state.get("coin_sltp_overrides", {}),
                    "atr_sl_enabled": atr_sl_enabled_for_display,
                    "atr_sl_mult": st.session_state.get("atr_sl_mult", 3.5),
                    "atr_tp_mult": st.session_state.get("atr_tp_mult", 3.0),
                }
                sltp_config = get_sltp_for_symbol(symbol, bot_settings_for_sltp)
                
                # Preset/Override ATR modundaysa, o çarpanları kullan
                if sltp_config['mode'] == 'ATR' and sltp_config.get('source') in ['preset', 'manual_override']:
                    atr_sl_mult = sltp_config['sl']
                    atr_tp_mult = sltp_config['tp']
                else:
                    atr_sl_mult = st.session_state.get("atr_sl_mult", 3.5)  # v52 GOLD
                    atr_tp_mult = st.session_state.get("atr_tp_mult", 3.0)
                
                dynamic_sl, dynamic_tp = calculate_dynamic_sl_tp(df_live, atr_sl_mult, atr_tp_mult)
                
                if dynamic_sl > 0:
                    atr_sl_display = f"%{dynamic_sl:.2f}"
                
                # Cache'e de yaz (auto_trade için)
                with _global_settings_lock:
                    if "dynamic_sltp" not in _GLOBAL_DATA_STORE:
                        _GLOBAL_DATA_STORE["dynamic_sltp"] = {}
                    _GLOBAL_DATA_STORE["dynamic_sltp"][symbol] = {
                        "sl_pct": dynamic_sl,
                        "tp_pct": dynamic_tp,
                        "df_live": df_live.copy() if vol_sizing_enabled else None,
                        "timestamp": time.time()
                    }
            except Exception as e:
                if random.randint(1, 100) == 1:
                    _append_log_txt(f"⚠️ ATR SL display hatası ({symbol}): {e}")
        
        # ✅ v12.1 YENİ: Smart Exit kontrolü (açık pozisyon varsa)
        smart_exit_display = "-"
        try:
            smart_exit_enabled = st.session_state.get("smart_exit_enabled", False)
            current_position = get_position_copy(symbol)
            
            if smart_exit_enabled and current_position and current_position.get("side") == "LONG":
                # Smart Exit ayarları - Kademeli RSI
                smart_exit_settings = {
                    "rsi_climax": st.session_state.get("rsi_climax", 85),
                    "rsi_danger": st.session_state.get("rsi_danger", 80),
                    "rsi_warning": st.session_state.get("rsi_warning", 70),
                    "bb_breach_pct": st.session_state.get("bb_exit_pct", 2.0),
                    "volume_climax_mult": st.session_state.get("volume_climax_mult", 3.0),
                    "volume_climax_auto": st.session_state.get("volume_climax_auto", False),  # v16: Volume Climax otomatik satış
                    "rsi_method": st.session_state.get("rsi_method", "sma")  # v16: UI'dan RSI metodu
                }
                
                # Smart Exit kontrolü yap
                smart_exit_result = check_smart_exit(df_live, current_position, smart_exit_settings)
                
                # Sonucu GLOBAL_DATA_STORE'a kaydet
                with _global_settings_lock:
                    if "smart_exit_signals" not in _GLOBAL_DATA_STORE:
                        _GLOBAL_DATA_STORE["smart_exit_signals"] = {}
                    _GLOBAL_DATA_STORE["smart_exit_signals"][symbol] = smart_exit_result
                
                # Display için
                if smart_exit_result.get("should_exit"):
                    exit_type = smart_exit_result.get("exit_type", "")
                    urgency = smart_exit_result.get("urgency", "")
                    urgency_emoji = "🔴" if urgency == "CRITICAL" else ("🟠" if urgency == "HIGH" else ("🟡" if urgency == "MEDIUM" else "🟢"))
                    
                    # Kademeli RSI için güncellenmiş type mapping
                    type_short = {
                        "RSI_CLIMAX": "RSI!!",           # CRITICAL
                        "RSI_DIVERGENCE_DANGER": "DIV!", # HIGH
                        "RSI_DIVERGENCE_WARNING": "DIV", # MEDIUM
                        "RSI_EXTREME": "RSI!",
                        "BB_BLAST": "BB!",
                        "VOLUME_CLIMAX": "VOL!",  # v16: VOL → VOL!
                        "RSI_DIVERGENCE": "DIV",
                        "SUPPLY_ZONE": "SUP"
                    }.get(exit_type, exit_type[:3] if exit_type else "-")
                    
                    smart_exit_display = f"{urgency_emoji}{type_short}"
                    
                    # ✅ v12.1: Otomatik Smart Exit (açıksa)
                    smart_exit_auto = st.session_state.get("smart_exit_auto", False)
                    action = smart_exit_result.get("action", "")
                    
                    # v16: TELEGRAM_ALERT - sadece bildirim gönder, satış yapma
                    if action == "TELEGRAM_ALERT":
                        # Volume Climax uyarısı - sadece Telegram, satış yok
                        _append_log_txt(f"📊 VOLUME CLIMAX UYARI: {symbol} ({', '.join(smart_exit_result.get('reasons', []))})")
                        send_telegram(f"📊 VOLUME CLIMAX UYARI: {symbol}\n⚠️ Hacim {smart_exit_result.get('details', {}).get('volume_ratio', 0):.1f}x ortalamanın üstünde!\n💡 Manuel kontrol önerilir")
                    elif smart_exit_auto and urgency in ["CRITICAL", "HIGH"]:
                        # ACİL ÇIKIŞ - final_sig'i SELL olarak override et
                        if action == "HARD_EXIT":
                            _append_log_txt(f"🎯 SMART EXIT AUTO: {symbol} {exit_type} tetiklendi! ({', '.join(smart_exit_result.get('reasons', []))})")
                            send_telegram(f"🎯 SMART EXIT: {symbol}\n📊 {exit_type} ({urgency})\n💡 {', '.join(smart_exit_result.get('reasons', []))}")
                            final_sig = "SELL"
                            final_idx = df_live.index[-1]
                            ref_px = live_price
                elif smart_exit_result.get("reasons"):
                    # Uyarı var ama çıkış yok
                    if any("⚠️" in r for r in smart_exit_result.get("reasons", [])):
                        smart_exit_display = "⚠️"
        except Exception as e:
            # ✅ v52 FIX: Hataları logla (%1 örnekleme - dar boğaz önleme)
            if random.randint(1, 100) == 1:
                _append_log_txt(f"⚠️ Smart Exit hatası ({symbol}): {e}")
        
        # ✅ v53 YENİ: Score Engine skoru varsa onu göster, yoksa Confluence skoru
        score_display = "-"
        rsi_display = "-"  # ✅ v8 YENİ: RSI kolonu
        div_display = "-"  # ✅ v45 NEW: Divergence kolonu
        vol_spike_display = "-"  # ✅ v45 NEW: Volume Spike kolonu
        stm_display = "-"  # ✅ v45 NEW: Short-Term Momentum kolonu
        candle_display = "-"  # ✅ v45 NEW: Candle Pattern kolonu
        if ai_mode_current == "Score Engine (MTF)":
            score_result = st.session_state.get(f"_score_result_{symbol}")
            if score_result:
                score_val = score_result.get("score", 0)
                action_val = score_result.get("action", "")
                # Emoji ile aksiyon göster
                action_emoji = {"ENTER": "🟢", "EXIT": "🔴", "PANIC_EXIT": "🔴🔴", "HOLD": "🟡", "WEAK_HOLD": "⚪"}.get(action_val, "")
                score_display = f"{action_emoji}{score_val}"
                
                # ✅ v8 YENİ: RSI değerlerini al (15m/1h/4h)
                raw_data = score_result.get("raw_data", {})
                rsi_15m = raw_data.get("15m", {}).get("rsi", 0)
                rsi_1h = raw_data.get("1h", {}).get("rsi", 0)
                rsi_4h = raw_data.get("4h", {}).get("rsi", 0)
                rsi_display = f"{rsi_15m:.0f}/{rsi_1h:.0f}/{rsi_4h:.0f}"
                
                # ✅ v45 NEW: Divergence bilgisini al
                div_data = score_result.get("v45_divergence", {})
                bearish_div = div_data.get("bearish", 0)
                bullish_div = div_data.get("bullish", 0)
                if bearish_div > 0.15:
                    div_display = f"⚠️ B:{bearish_div:.0%}"
                elif bullish_div > 0.15:
                    div_display = f"📈 L:{bullish_div:.0%}"
                else:
                    div_display = "-"
                
                # ✅ v45 NEW: Volume Spike bilgisini al
                vol_data = score_result.get("v45_volume_spike", {})
                if vol_data.get("has_spike"):
                    spike_ratio = vol_data.get("spike_ratio", 1.0)
                    direction = vol_data.get("direction", "NEUTRAL")
                    if direction == "SELL_PRESSURE":
                        vol_spike_display = f"🔴 {spike_ratio:.1f}x"
                    elif direction == "BUY_PRESSURE":
                        vol_spike_display = f"🟢 {spike_ratio:.1f}x"
                    else:
                        vol_spike_display = f"⚪ {spike_ratio:.1f}x"
                else:
                    vol_spike_display = "-"
                
                # ✅ v45 NEW: Short-Term Momentum bilgisini al
                stm_data = score_result.get("v45_stm", {})
                stm_mom = stm_data.get("momentum_pct", 0)
                stm_dir = stm_data.get("direction", "FLAT")
                if stm_dir == "STRONG_UP":
                    stm_display = f"🚀 +{stm_mom:.1f}%"
                elif stm_dir == "UP":
                    stm_display = f"📈 +{stm_mom:.1f}%"
                elif stm_dir == "STRONG_DOWN":
                    stm_display = f"📉 {stm_mom:.1f}%"
                elif stm_dir == "DOWN":
                    stm_display = f"⬇️ {stm_mom:.1f}%"
                else:
                    stm_display = f"➡️ {stm_mom:+.1f}%"
                
                # ✅ v74 UPDATE: Candle Pattern bilgisini al (v2 destekli)
                candle_data = score_result.get("v45_candle", {})
                candle_pattern = candle_data.get("pattern", "NONE")
                candle_dir = candle_data.get("direction", "NEUTRAL")
                candle_tier = candle_data.get("tier", 0)
                candle_blocked = candle_data.get("blocked", False)
                
                if candle_pattern != "NONE":
                    # v74: Tüm pattern'ler için emoji
                    pattern_emoji = {
                        # Tier 1
                        "THREE_BLACK_CROWS": "🦅",
                        "EVENING_STAR": "🌟",
                        "MORNING_STAR": "☀️",
                        # Tier 2
                        "BEARISH_ENGULFING": "🔴",
                        "GRAVESTONE_DOJI": "⚰️",
                        "DARK_CLOUD_COVER": "🌧️",
                        # Tier 3
                        "SHOOTING_STAR": "⭐",
                        "BULLISH_ENGULFING": "🟢",
                        "HAMMER": "🔨",
                        "HANGING_MAN": "🪢",
                        "BEARISH_HARAMI": "🔻",
                        "DOJI_AT_HIGH": "✖️",
                        "DOJI": "✖️"
                    }.get(candle_pattern, "🕯️")
                    
                    tier_str = f"T{candle_tier}" if candle_tier > 0 else ""
                    block_str = "🚫" if candle_blocked else ""
                    candle_display = f"{pattern_emoji}{tier_str}{block_str}"
                else:
                    candle_display = "-"
        elif confluence_score_result:
            score_display = f"{confluence_score_result['score']}"
        
        signal_table_data.append({
            "Sembol": symbol, 
            "Sinyal": signal_display, 
            "Skor": score_display,  # ✅ v53 FIX: Score Engine veya Confluence skoru
            "RSI": rsi_display,  # ✅ v8 YENİ: RSI 15m/1h/4h
            "Div": div_display,  # ✅ v45 NEW: RSI Divergence
            "Vol": vol_spike_display,  # ✅ v45 NEW: Volume Spike
            "STM": stm_display,  # ✅ v45 NEW: Short-Term Momentum
            "🕯️": candle_display,  # ✅ v45 NEW: Candle Pattern
            "Fiyat": f"{live_price:.6f}",
            "Ref Fiyat": f"{float(ref_px):.6f}", 
            "Zaman": time_display,
            "AI P_UP": f"{last_p_up:.3f}" if use_ai else "-", 
            "Eşik": f"{ai_buy_thr:.2f}/{ai_sell_thr:.2f}" if use_ai else "-",
            "Rejim/ADX": regime_display,
            "MTF": mtf_display,  # ✅ v12.1 YENİ: MTF Trend sütunu
            "SMC": smc_display,  # ✅ v12.1 YENİ: SMC sütunu
            "Sent": sentiment_display,  # ✅ v12.1 YENİ: Sentiment sütunu
            "ATR SL": atr_sl_display,  # ✅ v12.1 YENİ: ATR SL% sütunu
            "Exit": smart_exit_display,  # ✅ v12.1 YENİ: Smart Exit sütunu
            "LWM": lwm_status,
            "Mod": ai_mode
        })
        
        # ✅ v95 YENİ: UI sinyal değerini global store'a kaydet (LWM BUY sinyali filtresi için)
        # Bu sayede LWM re-entry kontrolü, UI'deki "Sinyal" sütunuyla aynı değeri görür
        try:
            with _global_settings_lock:
                if "ui_signals" not in _GLOBAL_DATA_STORE:
                    _GLOBAL_DATA_STORE["ui_signals"] = {}
                _GLOBAL_DATA_STORE["ui_signals"][symbol] = signal_display
        except:
            pass

        if final_sig:
            last_signals[symbol] = final_sig
            
            # ✅ v31 YENİ: Confluence size multiplier kaydet
            with _global_settings_lock:
                if "confluence_mult" not in _GLOBAL_DATA_STORE:
                    _GLOBAL_DATA_STORE["confluence_mult"] = {}
                _GLOBAL_DATA_STORE["confluence_mult"][symbol] = confluence_size_mult
            
            # ✅ YEDEK DOSYA YÖNTEMİ: UI döngüsünde direkt auto_trade çağır
            # Bu kanıtlanmış çalışan yöntem - gereksiz yeniden hesaplama yok
            enable_auto_trade = st.session_state.get("enable_auto_trade", False)
            
            # ✅ v93 YENİ: Bar Sync Mode kontrolü
            if enable_auto_trade and bar_sync_mode and not bar_sync_ready:
                # Bar sync mode açık ama dakika başı değil - trade yapma
                continue
            
            if enable_auto_trade:
                # ✅ v52 FIX: Cooldown timestamp'i GLOBAL_DATA_STORE'dan oku (thread-safe senkronizasyon)
                # Önceden session_state'ten okunuyordu ama auto_trade GLOBAL_DATA_STORE'a yazıyor
                # Bu iki sistem senkronize değildi!
                with _global_positions_lock:
                    last_buy_timestamps = _GLOBAL_DATA_STORE.get("last_buy_timestamps", {})
                    last_trade_time = last_buy_timestamps.get(symbol, 0)
                current_time = time.time()
                
                # ✅ CRITICAL FIX v10.1: COOLDOWN sadece YENİ POZİSYON AÇMA için uygulanır
                # EXIT sinyalleri (açık pozisyonu kapatma) COOLDOWN'dan muaf tutulmalı!
                # Aksi halde p_up düşünce SELL sinyali engellenip pozisyon açık kalıyor.
                
                # ✅ v10.2 FIX: Hem RAM hem DB'den pozisyon kontrol et
                # Pozisyon bazen sadece DB'de var ama RAM'e yüklenmemiş olabiliyor
                current_position_for_cooldown = None
                
                # 1. Önce RAM'den kontrol et
                with _global_positions_lock:
                    current_position_for_cooldown = _GLOBAL_DATA_STORE["positions"].get(symbol)
                
                # 2. RAM'de yoksa DB'den kontrol et
                if not current_position_for_cooldown and final_sig == "SELL":
                    try:
                        with get_db_conn() as conn:
                            c = conn.cursor()
                            c.execute("SELECT * FROM positions WHERE symbol=? AND status NOT IN ('CLOSED', 'FAILED_CLOSE')", (symbol,))
                            row = c.fetchone()
                            if row:
                                # ✅ v10.6 FIX: DB'den yüklemeden önce min notional kontrolü
                                # Eğer pozisyon dust ise (satılamaz), DB'den sil ve yükleme
                                db_qty = D(str(row['qty']))
                                current_price = D(str(live_price))
                                db_notional = db_qty * current_price if current_price > 0 else D(0)
                                
                                with _global_settings_lock:
                                    bot_settings = _GLOBAL_DATA_STORE.get("settings", {})
                                    exchange = bot_settings.get("exchange", "Binance Global")
                                
                                step, min_qty, _, min_notional = get_symbol_filters(exchange, symbol)
                                
                                if db_notional < (min_notional or D("5")) or db_qty < (min_qty or D("0")):
                                    # DUST POZİSYON - satılamaz, DB'den sil
                                    _append_log_txt(f"🧹 DUST CLEANUP: {symbol} - DB'deki pozisyon satılamaz (notional: ${db_notional:.2f} < min: $5). Siliniyor...")
                                    db_close_position(symbol)
                                    # current_position_for_cooldown = None kalacak, SELL tetiklenmeyecek
                                else:
                                    # ✅ v10.12 FIX: Silinmiş pozisyonları yükleme!
                                    with _deleted_positions_lock:
                                        if symbol in _DELETED_POSITIONS:
                                            _append_log_txt(f"🛡️ SYNC KORUMA: {symbol} silinmiş pozisyon, RAM'e yüklenmedi")
                                            continue
                                    
                                    # Normal pozisyon, yükle
                                    current_position_for_cooldown = {
                                        "side": row['side'],
                                        "entry_price": D(str(row['entry_price'])),
                                        "qty": db_qty,
                                        "sl": D(str(row['sl_price'])),
                                        "tp": D(str(row['tp_price'])),
                                        "status": row['status']
                                    }
                                    # DB'den bulduysak RAM'e de yükle (senkronizasyon)
                                    with _global_positions_lock:
                                        if symbol not in _GLOBAL_DATA_STORE["positions"]:
                                            _GLOBAL_DATA_STORE["positions"][symbol] = current_position_for_cooldown
                                            _append_log_txt(f"🔄 SYNC: {symbol} pozisyonu DB'den RAM'e yüklendi (EXIT check)")
                    except Exception as e:
                        _append_log_txt(f"⚠️ EXIT check DB error: {e}")
                
                # ✅ v10.3 FIX: DB/RAM'de pozisyon yoksa bile WALLET'ta bakiye varsa kontrol et
                # Bu, PARTIAL FILL RECOVERY'nin BUY sırasında çalışamaması durumunu kapsar
                if not current_position_for_cooldown and final_sig == "SELL":
                    try:
                        # Ayarları oku
                        with _global_settings_lock:
                            bot_settings = _GLOBAL_DATA_STORE.get("settings", {})
                            api_key = bot_settings.get("api_key_input")
                            secret = bot_settings.get("secret_input")
                            exchange = bot_settings.get("exchange")
                            dry_run_state = bot_settings.get("dry_run", True)
                            enable_sl_tp = bot_settings.get("enable_sl_tp", False)
                            stop_loss_pct = bot_settings.get("sl_pct", 0.03)
                            sl_tp_mode = bot_settings.get("sl_tp_mode_radio", "Sabit SL/TP")
                        
                        if not dry_run_state and api_key and secret:
                            base_asset = symbol.replace("USDT", "").replace("BUSD", "").replace("USDC", "")
                            wallet_balance = get_balance(exchange, api_key, secret, base_asset)
                            
                            if wallet_balance and wallet_balance > 0:
                                current_price = D(str(live_price))
                                notional_value = wallet_balance * current_price if current_price > 0 else D(0)
                                
                                step, min_qty, _, min_notional = get_symbol_filters(exchange, symbol)
                                
                                # Min notional ve min qty kontrolü
                                if notional_value >= (min_notional or D("5")) and wallet_balance >= (min_qty or D("0")):
                                    _append_log_txt(f"🔍 ORPHAN POSITION DETECTED: {symbol} - {wallet_balance} adet wallet'ta (${notional_value:.2f})")
                                    
                                    # Pozisyon oluştur
                                    if enable_sl_tp:
                                        is_trailing_mode = (sl_tp_mode == "İz Süren Stop (Trailing SL)")
                                        sl_pct_val = D(str(stop_loss_pct))/D(100)
                                        sl_price = current_price * (D(1) - sl_pct_val)
                                        tp_price = current_price if is_trailing_mode else current_price
                                        
                                        orphan_pos = {
                                            "side": "LONG",
                                            "entry_price": current_price,
                                            "qty": wallet_balance,
                                            "sl": sl_price,
                                            "tp": tp_price,
                                            "status": "OPEN",
                                            "retry_count": 0
                                        }
                                        
                                        current_position_for_cooldown = orphan_pos
                                        
                                        # RAM ve DB'ye kaydet
                                        with _global_positions_lock:
                                            _GLOBAL_DATA_STORE["positions"][symbol] = orphan_pos
                                        db_save_position(symbol, orphan_pos, priority=True)
                                        _append_log_txt(f"✅ ORPHAN POSITION SAVED: {symbol} - Şimdi SELL işlenecek")
                    except Exception as e:
                        _append_log_txt(f"⚠️ ORPHAN POSITION CHECK ERROR: {e}")
                
                # Sinyal EXIT mi? (SELL + LONG pozisyon var = EXIT, pozisyonu kapatma)
                # ✅ v10.18 FIX: CLOSING pozisyonları tekrar tetikleme! Zaten satış emri verilmiş.
                pos_status = current_position_for_cooldown.get("status", "") if current_position_for_cooldown else ""
                is_exit_signal = (final_sig == "SELL" and 
                                  current_position_for_cooldown and 
                                  current_position_for_cooldown.get("side") == "LONG" and
                                  pos_status in ("OPEN", "UPDATING_SL"))  # CLOSING ve FAILED_CLOSE çıkarıldı!
                
                # ✅ v10.18: CLOSING durumundaysa log bas ama işlem yapma
                is_already_closing = (final_sig == "SELL" and 
                                      current_position_for_cooldown and 
                                      pos_status in ("CLOSING", "FAILED_CLOSE"))
                
                # ✅ v10.4 FIX: COOLDOWN SADECE BUY İÇİN!
                # SELL sinyalleri hiçbir zaman COOLDOWN'a takılmamalı
                if final_sig == "SELL":
                    # SELL için COOLDOWN YOK - direkt işle
                    if is_exit_signal:
                        _append_log_txt(f"🚨 EXIT SIGNAL: {symbol} SELL (pozisyon kapatılıyor)")
                        auto_trade(symbol, final_sig, ref_px)
                        st.session_state[f"last_auto_trade_{symbol}"] = final_sig
                        st.session_state[f"last_signal_time_{symbol}"] = final_idx
                        st.session_state[f"last_trade_timestamp_{symbol}"] = current_time
                        # ✅ v52 FIX: GLOBAL_DATA_STORE'a da yaz (senkronizasyon)
                        with _global_positions_lock:
                            if "last_buy_timestamps" not in _GLOBAL_DATA_STORE:
                                _GLOBAL_DATA_STORE["last_buy_timestamps"] = {}
                            _GLOBAL_DATA_STORE["last_buy_timestamps"][symbol] = current_time
                    elif is_already_closing:
                        # ✅ v10.18: Pozisyon zaten kapatılıyor, tekrar tetikleme
                        pass  # Sessiz geç, spam log'u önle
                    # else: pozisyon yok, SELL yapılacak bir şey yok
                    
                elif final_sig == "BUY":
                    # ✅ v10.5 FIX: BUY için COOLDOWN - ÖNCE kontrol et, SONRA duplicate check
                    # ✅ v52 FIX: Cooldown değerini session_state'ten oku (UI ayarı)
                    cooldown_seconds = st.session_state.get("cooldown_seconds", 60)
                    
                    # COOLDOWN her zaman uygulanmalı, signal_idx değişse bile!
                    if current_time - last_trade_time < cooldown_seconds:
                        _append_log_txt(f"⏳ COOLDOWN: {symbol} BUY signal ignored (son işlemden {current_time - last_trade_time:.1f}s, cooldown: {cooldown_seconds}s)")
                    else:
                        # ✅ v53.49: Kayıp bazlı dinamik cooldown kontrolü
                        is_loss_blocked, remaining_sec, loss_info = _check_loss_cooldown(symbol)
                        if is_loss_blocked:
                            loss_pct = loss_info.get("loss_pct", 0)
                            _append_log_txt(f"🛡️ LOSS_COOLDOWN: {symbol} BUY engellendi (önceki kayıp: {loss_pct:+.2f}%, {remaining_sec}s kaldı)")
                        else:
                            # COOLDOWN geçti, şimdi duplicate check
                            if st.session_state.get(f"last_auto_trade_{symbol}") != final_sig or \
                               st.session_state.get(f"last_signal_time_{symbol}") != final_idx:
                                # ✅ v8 FIX: SKIP durumunda retry - state'i sadece başarılı işlemde güncelle
                                trade_result = auto_trade(symbol, final_sig, ref_px)
                                
                                # Başarılı ise (OK veya pozisyon açıldı) state güncelle
                                if trade_result == "OK" or "pozisyon" in str(trade_result).lower():
                                    st.session_state[f"last_auto_trade_{symbol}"] = final_sig
                                    st.session_state[f"last_signal_time_{symbol}"] = final_idx
                                    st.session_state[f"last_trade_timestamp_{symbol}"] = current_time
                                    # Reset retry counter
                                    st.session_state[f"buy_retry_count_{symbol}"] = 0
                                else:
                                    # SKIP veya hata - retry counter artır
                                    retry_count = st.session_state.get(f"buy_retry_count_{symbol}", 0) + 1
                                    st.session_state[f"buy_retry_count_{symbol}"] = retry_count
                                    
                                    if retry_count <= 5:
                                        _append_log_txt(f"🔄 RETRY: {symbol} BUY başarısız ({trade_result}), sonraki döngüde tekrar denenecek ({retry_count}/5)")
                                    else:
                                        # Max retry'a ulaşıldı, bu sinyali atla
                                        st.session_state[f"last_auto_trade_{symbol}"] = final_sig
                                        st.session_state[f"last_signal_time_{symbol}"] = final_idx
                                        st.session_state[f"buy_retry_count_{symbol}"] = 0
                                        _append_log_txt(f"⛔ MAX RETRY: {symbol} BUY 5 denemede başarısız, sinyal atlanıyor")
        
        elif use_ai and ai_mode == "ZigZag + AI onay":
            try:
                z_sig, z_idx = _zigzag_last(df_live)
                if z_sig is not None and z_idx is not None:
                    session_key = f"last_logged_reject_{symbol}"
                    if st.session_state.get(session_key) != z_idx:
                        ai_score = df_live.loc[z_idx, 'AI_P_UP']
                        
                        # ai_buy_thr burada zaten 'ai_predict_for' tarafından doğru ayarlandı
                        ai_thr = ai_buy_thr
                        
                        log_msg = ""
                        if z_sig == "BUY" and ai_score < ai_thr:
                            log_msg = f"AI FİLTRESİ (BUY): {symbol} ZigZag sinyali (BUY) AI tarafından engellendi. " \
                                      f"AI Skoru: {ai_score*100:.1f}% (Eşik: {ai_thr*100:.1f}%)"
                        elif z_sig == "SELL" and ai_score > ai_sell_thr: # Sell için ai_sell_thr kullanılır
                             log_msg = f"AI FİLTRESİ (SELL): {symbol} ZigZag sinyali (SELL) AI tarafından engellendi. " \
                                       f"AI Skoru: {ai_score*100:.1f}% (Eşik Alt Sınır: {ai_sell_thr*100:.1f}%)"
                        
                        if log_msg:
                            _append_log_txt(log_msg)
                            st.session_state[session_key] = z_idx
            except Exception as e:
                _append_log_txt(f"UYARI: AI Filtre loglaması sırasında hata: {e}")
        
        # ✅ YENİ BLOK: "AI-only" modu için "Kıl Payı Kaçtı" loglaması
        elif use_ai and ai_mode == "AI-only":
            try:
                # Eşiğe ne kadar yakın olunca loglayalım? (Örn: %2.5)
                AI_LOG_PROXIMITY = D("0.025") 
                
                last_p_up = D(str(p_up.iat[-1])) # Son barın p_up skoru
                buy_thr = D(str(ai_buy_thr))     # <-- HATA DÜZELTİLDİ (Artık tanımlı)
                sell_thr = D(str(ai_sell_thr))   # <-- HATA DÜZELTİLDİ (Artık tanımlı)
                
                is_close_to_buy = (last_p_up < buy_thr) and ((buy_thr - last_p_up) <= AI_LOG_PROXIMITY)
                is_close_to_sell = (last_p_up > sell_thr) and ((last_p_up - sell_thr) <= AI_LOG_PROXIMITY)

                log_msg = None

                if is_close_to_buy:
                    log_msg = (
                        f"AI BİLGİ (AI-only): {symbol} [BUY] sinyal sınırına yaklaştı. "
                        f"Skor: {last_p_up*100:.1f}% (Eşik: {buy_thr*100:.1f}%)"
                    )
                elif is_close_to_sell:
                    log_msg = (
                        f"AI BİLGİ (AI-only): {symbol} [SELL] sinyal sınırına yaklaştı. "
                        f"Skor: {last_p_up*100:.1f}% (Eşik: {sell_thr*100:.1f}%)"
                    )

                if log_msg:
                    # Log kirliliğini önlemek için session_state kullan
                    session_key = f"last_logged_ai_near_miss_{symbol}"
                    now = time.time()
                    last_log_time = st.session_state.get(session_key, 0)
                    
                    # Son 10 dakika (600 saniye) içinde logladıysak, tekrar loglama
                    if (now - last_log_time) > 600:
                        _append_log_txt(log_msg)
                        st.session_state[session_key] = now
            
            except Exception as e:
                _append_log_txt(f"UYARI: AI 'near miss' loglaması sırasında hata: {e}")
        # --- YENİ BLOK SONU ---
        
        # ✅ v53: Score Engine için "near miss" loglaması
        elif use_ai and ai_mode == "Score Engine (MTF)":
            try:
                score_result = st.session_state.get(f"_score_result_{symbol}", {})
                if score_result:
                    score = score_result.get("score", 50)
                    action = score_result.get("action", "HOLD")
                    enter_thr = score_result.get("thresholds", {}).get("enter", st.session_state.get("score_enter", 60))
                    
                    # ✅ v95.4: Near miss mesafesi artık UI'den ayarlanabilir
                    near_miss_distance = st.session_state.get("near_miss_distance", 5)
                    if action == "HOLD" and score >= (enter_thr - near_miss_distance):
                        session_key = f"last_logged_score_near_miss_{symbol}"
                        now = time.time()
                        last_log_time = st.session_state.get(session_key, 0)
                        
                        if (now - last_log_time) > 600:  # 10 dk
                            # ✅ v53.51: Neden BUY olmadığını da logla
                            block_reason = score_result.get("reason", "")
                            debug_info = score_result.get("v53_debug", {})
                            
                            # RSI kontrolü
                            rsi_check = debug_info.get("rsi_check", {})
                            rsi_vals = debug_info.get("rsi_values", {})
                            rsi_thr = debug_info.get("rsi_thresholds", {})
                            
                            rsi_status = ""
                            if not rsi_check.get("15m_ok", True):
                                rsi_status += f" RSI_15m={rsi_vals.get('rsi_15m', '?')}<{rsi_thr.get('enter_15m_min', '?')}"
                            if not rsi_check.get("1h_ok", True):
                                rsi_status += f" RSI_1h={rsi_vals.get('rsi_1h', '?')}<{rsi_thr.get('enter_1h_min', '?')}"
                            if not rsi_check.get("4h_ok", True):
                                rsi_status += f" RSI_4h={rsi_vals.get('rsi_4h', '?')}<{rsi_thr.get('enter_4h_min', '?')}"
                            
                            # Block type tespiti
                            if "DIV_BLOCK" in block_reason:
                                block_type = "DIV_BLOCK"
                            elif "VOL_BLOCK" in block_reason:
                                block_type = "VOL_BLOCK"
                            elif "STM_BLOCK" in block_reason:
                                block_type = "STM_BLOCK"
                            elif "CANDLE_BLOCK" in block_reason:
                                block_type = "CANDLE_BLOCK"
                            elif "MOM_BLOCK" in block_reason:
                                block_type = "MOM_BLOCK"
                            elif "RSI_OVERBOUGHT_BLOCK" in block_reason:
                                block_type = "RSI_OVERBOUGHT_BLOCK"
                            elif "EXIT_" in block_reason:
                                block_type = "EXIT_BLOCK"
                            elif "RSI_BLOCK" in block_reason:
                                block_type = f"RSI_BLOCK:{rsi_status.strip()}"
                            elif score >= enter_thr:
                                # ✅ v53.52 FIX: Skor yeterli ama HOLD - bilinmeyen block
                                block_type = f"UNKNOWN_BLOCK:{block_reason[:50]}"
                            else:
                                block_type = "SCORE_LOW"
                            
                            _append_log_txt(
                                f"📊 NEAR_MISS: {symbol} Skor={score}/{enter_thr} → {block_type}"
                            )
                            st.session_state[session_key] = now
            except Exception as e:
                pass  # Sessizce geç

        if symbol in st.session_state["watchlist"]: 
            # ... (Grafik çizdirme kodları buradan başlar, değişiklik yok) ...
            with _global_positions_lock:
                current_position = _GLOBAL_DATA_STORE["positions"].get(symbol)

            # ✅ v45 PERF: Grafik için son 50 bar (hızlı rendering)
            df_chart = df_live.tail(100).copy()
            
            fig = go.Figure(data=[go.Candlestick(x=df_chart.index, open=df_chart['open'], high=df_chart['high'], low=df_chart['low'], close=df_chart['close'], name='Klines')])
            buy_pivots = df_chart[df_chart["Buy"]].copy(); sell_pivots = df_chart[df_chart["Sell"]].copy()
            fig.add_trace(go.Scatter(x=buy_pivots.index, y=buy_pivots['pivot_price'], mode='markers', name='Buy Pivot', marker=dict(symbol='triangle-up', size=10, color='green')))
            fig.add_trace(go.Scatter(x=sell_pivots.index, y=sell_pivots['pivot_price'], mode='markers', name='Sell Pivot', marker=dict(symbol='triangle-down', size=10, color='red')))
            if use_ai:
                std_dev = df_chart['close'].std(); ai_buys = df_chart[df_chart["AI_Buy"]].copy(); ai_sells = df_chart[df_chart["AI_Sell"]].copy()
                if not ai_buys.empty: fig.add_trace(go.Scatter(x=ai_buys.index, y=ai_buys['low'] - (std_dev * 0.2), mode='markers', name='AI Buy', marker=dict(symbol='circle', size=6, color='yellow', opacity=0.7)))
                if not ai_sells.empty: fig.add_trace(go.Scatter(x=ai_sells.index, y=ai_sells['high'] + (std_dev * 0.2), mode='markers', name='AI Sell', marker=dict(symbol='x', size=6, color='orange', opacity=0.7)))

            if current_position:
                sl_tp_mode = st.session_state.get("sl_tp_mode_radio", "Sabit SL/TP"); is_trailing_mode = (sl_tp_mode == "İz Süren Stop (Trailing SL)")
                # ✅ v40.4 FIX: sl/tp None olabilir (SL/TP Takibi kapalıyken)
                entry_price = float(current_position.get('entry_price') or 0)
                sl_price = float(current_position.get('sl') or 0)
                tp_or_hwm_price = float(current_position.get('tp') or 0)
                
                if entry_price > 0:
                    fig.add_hline(y=entry_price, line_dash="dash", line_color="green", annotation_text=f"ENTRY: {entry_price:.6f}", annotation_position="bottom right")
                
                # ✅ v40.4 FIX: SL/TP None ise çizgi çizme
                if sl_price > 0:
                    sl_label = "TRAIL SL" if is_trailing_mode else "SL"
                    retry_count_badge = ""
                    if current_position.get("retry_count", 0) > 0:
                        retry_count_badge = f" [RETRY: {current_position['retry_count']}]"
                    fig.add_hline(y=sl_price, line_dash="dash", line_color="red", annotation_text=f"{sl_label}: {sl_price:.6f}{retry_count_badge}", annotation_position="bottom right")
                
                if tp_or_hwm_price > 0:
                    if is_trailing_mode:
                        fig.add_hline(y=tp_or_hwm_price, line_dash="dash", line_color="cyan", annotation_text=f"HWM: {tp_or_hwm_price:.6f}", annotation_position="top right")
                    else:
                        fig.add_hline(y=tp_or_hwm_price, line_dash="dash", line_color="blue", annotation_text=f"TP: {tp_or_hwm_price:.6f}", annotation_position="top right")

            fig.update_layout(title=f'{symbol} ({int_str}) - Fiyat: {live_price:.6f}', xaxis_rangeslider_visible=False, height=500)
            st.plotly_chart(fig, use_container_width=True)


    st.subheader("Watchlist Durumu")
    if signal_table_data:
        df_signals = pd.DataFrame(signal_table_data)
        # v16: Skor'a göre büyükten küçüğe sırala
        if "Skor" in df_signals.columns:
            # Skor kolonundan sayıyı çıkar (örn: "🔴35" → 35, "🔴🔴21" → 21, "75/100" → 75)
            def extract_score(x):
                s = str(x)
                # Emoji'leri ve özel karakterleri kaldır, sadece sayıları al
                numbers = re.findall(r'\d+', s)
                if numbers:
                    return float(numbers[0])  # İlk sayıyı al
                return 0
            df_signals["_sort_key"] = df_signals["Skor"].apply(extract_score)
            df_signals = df_signals.sort_values("_sort_key", ascending=False).drop(columns=["_sort_key"])
        elif "AI P_UP" in df_signals.columns:
            df_signals["_sort_key"] = pd.to_numeric(df_signals["AI P_UP"], errors='coerce').fillna(0)
            df_signals = df_signals.sort_values("_sort_key", ascending=False).drop(columns=["_sort_key"])
        
        # ✅ v10.18: Sinyal kolonunu emoji ile göster
        def add_signal_emoji(row):
            sig = row["Sinyal"]
            if sig == "BUY":
                return "🟢 BUY"
            elif sig == "SELL":
                return "🔴 SELL"
            elif sig == "NÖTR":
                return "⚪ NÖTR"
            return sig
        
        df_signals["Sinyal"] = df_signals.apply(add_signal_emoji, axis=1)
        st.dataframe(df_signals, use_container_width=True, hide_index=True, key=f"signals_{int(time.time()*1000) % 100000}")
        
        # Sinyal özeti
        buy_count = len(df_signals[df_signals["Sinyal"].str.contains("BUY")])
        sell_count = len(df_signals[df_signals["Sinyal"].str.contains("SELL")])
        neutral_count = len(df_signals[df_signals["Sinyal"].str.contains("NÖTR")])
        st.caption(f"📊 Toplam: {len(df_signals)} | 🟢 BUY: {buy_count} | 🔴 SELL: {sell_count} | ⚪ NÖTR: {neutral_count}")
    else:
        st.caption("Watchlist boş veya veri yüklenemedi.")

    st.subheader("Aktif Pozisyonlar (Veritabanı)")
    open_positions_data = []
    
    # ✅ v10.35 FIX: DB = SINGLE SOURCE OF TRUTH
    # RAM senkronizasyon sorunları var, UI için direkt DB'den oku
    open_positions = {}
    
    # 1. DB'deki tüm açık pozisyonları al (MASTER)
    try:
        with get_db_conn() as conn:
            c = conn.cursor()
            # ✅ v10.37 FIX: Explicit query ile debug
            query = "SELECT * FROM positions WHERE status NOT IN ('CLOSED', 'FAILED_CLOSE')"
            c.execute(query)
            rows = c.fetchall()
            
            for row in rows:
                symbol = row['symbol']
                # ✅ v45 FIX: sl_price/tp_price NULL olabilir (SL/TP Takibi kapalıyken)
                sl_val = D(str(row['sl_price'])) if row['sl_price'] is not None else None
                tp_val = D(str(row['tp_price'])) if row['tp_price'] is not None else None
                
                open_positions[symbol] = {
                    "side": row['side'],
                    "entry_price": D(str(row['entry_price'])),
                    "qty": D(str(row['qty'])),
                    "sl": sl_val,
                    "tp": tp_val,
                    "retry_count": row['retry_count'],
                    "status": row['status']
                }
    except Exception as e:
        _append_log_txt(f"⚠️ UI: DB pozisyon okuması hatası: {type(e).__name__} - {e}")
        # Fallback: RAM'den oku
        with _global_positions_lock:
            open_positions = deepcopy(_GLOBAL_DATA_STORE.get("positions", {}))
    
    # ✅ v10.37 FIX: DB boşsa RAM'e de bak (sync gecikmesi durumu)
    if not open_positions:
        with _global_positions_lock:
            ram_positions = _GLOBAL_DATA_STORE.get("positions", {})
            for symbol, pos in ram_positions.items():
                if pos.get("status") not in ("CLOSED", "FAILED_CLOSE", "RESERVING"):
                    open_positions[symbol] = deepcopy(pos)

    if open_positions:
        sl_tp_mode = st.session_state.get("sl_tp_mode_radio", "Sabit SL/TP"); is_trailing_mode = (sl_tp_mode == "İz Süren Stop (Trailing SL)")
        sl_col_label = "Trail SL" if is_trailing_mode else "SL"; tp_col_label = "HWM" if is_trailing_mode else "TP"

        for symbol, pos in open_positions.items():
            # ✅ BUG FIX: CLOSED hariç tüm pozisyonları göster (CLOSING dahil)
            # ✅ v10.17 FIX: RESERVING/PENDING_BUY da gösterme (geçici rezervasyonlar)
            current_status = pos.get("status", "OPEN")
            current_side = pos.get("side", "")
            if current_status in ("CLOSED", "FAILED_CLOSE", "RESERVING"):
                continue  # Bu pozisyonları UI'da gösterme
            if current_side == "PENDING_BUY":
                continue  # Geçici rezervasyonları gösterme
            
            _, live_price_float = data_results.get(symbol, (None, None))
            
            live_price = D(str(live_price_float)) if live_price_float else D(0)
            pnl_pct = D(0)
            
            # ✅ v10.16 FIX: Güvenli erişim (.get() ile)
            entry_price = pos.get('entry_price', D(0))
            pos_side = pos.get('side', 'LONG')
            # ✅ v45 FIX: sl/tp None olabilir
            pos_sl = pos.get('sl') or D(0)
            pos_tp = pos.get('tp') or D(0)
            
            if entry_price > 0 and live_price > 0:
                if pos_side == 'LONG': pnl_pct = (live_price - entry_price) / entry_price * D(100)
            
            # Status badge ekle
            status_badge = ""
            if current_status == "CLOSING":
                status_badge = " 🔄"
            elif current_status == "UPDATING_SL":
                status_badge = " 📊"
            
            retry_badge = ""
            if pos.get("retry_count", 0) > 0:
                 retry_badge = f" ⚠️({pos.get('retry_count', 0)})"
            
            # ✅ v12.1 YENİ: Smart Exit durumu göster
            smart_exit_display = "-"
            smart_exit_enabled = st.session_state.get("smart_exit_enabled", False)
            if smart_exit_enabled:
                try:
                    smart_exit_data = _GLOBAL_DATA_STORE.get("smart_exit_signals", {}).get(symbol, {})
                    if smart_exit_data and smart_exit_data.get("should_exit"):
                        exit_type = smart_exit_data.get("exit_type", "")
                        urgency = smart_exit_data.get("urgency", "")
                        urgency_emoji = "🔴" if urgency == "CRITICAL" else ("🟠" if urgency == "HIGH" else ("🟡" if urgency == "MEDIUM" else "🟢"))
                        
                        # Kademeli RSI için güncellenmiş mapping
                        type_short = {
                            "RSI_CLIMAX": "RSI!!",
                            "RSI_DIVERGENCE_DANGER": "DIV!",
                            "RSI_DIVERGENCE_WARNING": "DIV",
                            "RSI_EXTREME": "RSI!",
                            "BB_BLAST": "BB!",
                            "VOLUME_CLIMAX": "VOL",
                            "RSI_DIVERGENCE": "DIV",
                            "SUPPLY_ZONE": "SUP"
                        }.get(exit_type, exit_type[:3])
                        
                        smart_exit_display = f"{urgency_emoji}{type_short}"
                except Exception as e:
                    if random.randint(1, 100) == 1:
                        _append_log_txt(f"⚠️ Smart Exit UI display hatası: {e}")
                 
            open_positions_data.append({
                "Sembol": f"{symbol}{status_badge}{retry_badge}", 
                "Yön": pos_side, 
                "Giriş Fiyatı": f"{entry_price:.6f}",
                "Canlı Fiyat": f"{live_price:.6f}", 
                # ✅ v45 FIX: SL/TP None ise "-" göster
                sl_col_label: f"{pos_sl:.6f}" if pos_sl and pos_sl > 0 else "-",
                tp_col_label: f"{pos_tp:.6f}" if pos_tp and pos_tp > 0 else "-", 
                "P&L (%)": f"{pnl_pct:+.2f}%",
                "Exit": smart_exit_display,  # ✅ v12.1 YENİ
                "Retry": f"{pos.get('retry_count', 0)}"
            })
        # ✅ Unique key ile zorla güncelleme
        st.dataframe(pd.DataFrame(open_positions_data), use_container_width=True, hide_index=True, key=f"positions_{int(time.time()*1000) % 100000}")
    else:
        st.caption("Veritabanında 'OPEN' statüsünde pozisyon bulunmuyor (veya oturuma yüklenemedi).")

    st.subheader("Manuel İşlem (Demo/Hızlı İşlem)")
    st.caption("Not: 'Şimdi SAT' butonu, varsa açık pozisyonunuzu veya tüm base varlığınızı satar.")
    manual_symbols = [s for s in st.session_state["watchlist"] if s in data_results] 
    c1, c2, c3 = st.columns(3)
    manual_symbol = c1.selectbox("Sembol Seç", manual_symbols if manual_symbols else ["(Watchlist Boş)"], key="manual_symbol_select", disabled=not manual_symbols)
    if manual_symbol != "(Watchlist Boş)":
        with c2:
            if st.button("🟢 Şimdi AL", key=f"m_buy_{manual_symbol}"):
                msg=manual_market_order_for(manual_symbol,"BUY"); st.success("AL emri gönderildi.") if msg=="OK" else st.error(msg)
        with c3:
            if st.button("🔴 Şimdi SAT (Tümünü)", key=f"m_sell_{manual_symbol}"):
                msg=manual_market_order_for(manual_symbol,"SELL"); st.success("SAT emri gönderildi.") if msg=="OK" else st.error(msg)
else:
    st.info("Watchlist boş. Manuel olarak ekleyin veya Piyasa Tarayıcı'yı çalıştırın.")

st.subheader("İşlem Performans Özeti")
df_logs = db_fetch_trade_logs(limit=5000)
if not df_logs.empty:
    df_filled = df_logs[df_logs["status"].isin(["FILLED", "PARTIALLY_FILLED", "DRY-RUN"])].copy()
    c1, c2, c3, c4 = st.columns(4)
    buy_count = len(df_filled[df_filled["side"] == "BUY"]); sell_count = len(df_filled[df_filled["side"] == "SELL"])
    slips = pd.to_numeric(df_filled["slippage_pct"], errors='coerce').dropna(); avg_slip = slips.abs().mean()
    avg_slip_str = f"{avg_slip:.3f}" if not pd.isna(avg_slip) else "N/A"
    c1.metric("Toplam Başarılı İşlem (DB)", len(df_filled)); c2.metric("Alım (BUY)", buy_count)
    c3.metric("Satım (SELL)", sell_count); c4.metric("Ort. Kayma (%)", avg_slip_str)
    
    # ✅ v10.40: Toplam Kar/Zarar Özeti (TÜM İŞLEMLER - 5000'e kadar)
    try:
        df_pnl = df_filled[df_filled["status"].isin(["FILLED", "PARTIALLY_FILLED"])].copy()
        df_pnl["cumm_quote"] = pd.to_numeric(df_pnl["cumm_quote"], errors='coerce').fillna(0)
        
        total_buy = df_pnl[df_pnl["side"] == "BUY"]["cumm_quote"].sum()
        total_sell = df_pnl[df_pnl["side"] == "SELL"]["cumm_quote"].sum()
        realized_pnl = total_sell - total_buy
        pnl_pct = (realized_pnl / total_buy * 100) if total_buy > 0 else 0
        
        # Sembol bazlı kar/zarar
        symbol_pnl = {}
        for sym in df_pnl["symbol"].unique():
            sym_df = df_pnl[df_pnl["symbol"] == sym]
            sym_buy = sym_df[sym_df["side"] == "BUY"]["cumm_quote"].sum()
            sym_sell = sym_df[sym_df["side"] == "SELL"]["cumm_quote"].sum()
            if sym_buy > 0 or sym_sell > 0:
                symbol_pnl[sym] = {"buy": sym_buy, "sell": sym_sell, "pnl": sym_sell - sym_buy}
        
        st.markdown("---")
        st.markdown("##### 💰 Toplam Kar/Zarar (Gerçekleşen - Tüm İşlemler)")
        pnl_c1, pnl_c2, pnl_c3, pnl_c4 = st.columns(4)
        pnl_c1.metric("Toplam Alım", f"${total_buy:.2f}")
        pnl_c2.metric("Toplam Satım", f"${total_sell:.2f}")
        pnl_color = "🟢" if realized_pnl >= 0 else "🔴"
        pnl_c3.metric("Net Kar/Zarar", f"{pnl_color} ${realized_pnl:+.2f}")
        pnl_c4.metric("Getiri (%)", f"{pnl_pct:+.2f}%")
        
        # En iyi/kötü semboller
        if symbol_pnl:
            sorted_pnl = sorted(symbol_pnl.items(), key=lambda x: x[1]["pnl"], reverse=True)
            pnl_details = []
            for sym, data in sorted_pnl[:5]:  # Top 5 göster
                pnl_icon = "🟢" if data["pnl"] >= 0 else "🔴"
                pnl_details.append(f"{pnl_icon} **{sym}**: ${data['pnl']:+.2f}")
            if pnl_details:
                st.caption("Sembol Bazlı (Top 5): " + " | ".join(pnl_details))
    except Exception as e:
        if random.randint(1, 100) == 1:
            _append_log_txt(f"⚠️ PnL hesaplaması hatası: {e}")
    
    # ✅ v17: Trade Analytics Metrikleri
    try:
        analytics_metrics = calculate_performance_metrics(last_n=50)
        if analytics_metrics and analytics_metrics.get('total_trades', 0) > 0:
            st.markdown("---")
            st.markdown("##### 📊 Trade Analytics (Son 50 İşlem)")
            
            an_c1, an_c2, an_c3, an_c4, an_c5 = st.columns(5)
            
            win_rate = analytics_metrics.get('win_rate', 0)
            win_emoji = "🟢" if win_rate >= 50 else "🔴"
            an_c1.metric("Win Rate", f"{win_emoji} {win_rate:.1f}%")
            
            exp = analytics_metrics.get('expectancy', 0)
            exp_emoji = "🟢" if exp >= 0 else "🔴"
            an_c2.metric("Expectancy", f"{exp_emoji} {exp:+.2f}%")
            
            avg_r = analytics_metrics.get('avg_r_multiple', 0)
            r_emoji = "🟢" if avg_r >= 0 else "🔴"
            an_c3.metric("Avg R", f"{r_emoji} {avg_r:+.2f}R")
            
            total = analytics_metrics.get('total_trades', 0)
            wins = analytics_metrics.get('winning_trades', 0)
            losses = analytics_metrics.get('losing_trades', 0)
            an_c4.metric("Win/Loss", f"✅{wins} / ❌{losses}")
            
            consec_loss = analytics_metrics.get('max_consecutive_loss', 0)
            cl_emoji = "🟢" if consec_loss < 3 else "🟡" if consec_loss < 5 else "🔴"
            an_c5.metric("Max Üst Üste Kayıp", f"{cl_emoji} {consec_loss}")
            
            # Kill-Switch Kontrolü
            kill_switch = check_kill_switch(max_consecutive_loss=5, min_expectancy=-2.0, rolling_window=20)
            if kill_switch.get('should_stop'):
                st.error(f"⚠️ **KILL-SWITCH UYARI:** {kill_switch.get('reason')}")
            
            # ✅ v17: KillSwitchManager durumu
            try:
                ks_mgr = get_kill_switch_manager()
                ks_status = ks_mgr.get_status()
                if ks_status.get("enabled"):
                    if ks_status.get("is_paused"):
                        remaining = ""
                        if ks_status.get("pause_until"):
                            try:
                                pause_until = datetime.fromisoformat(ks_status["pause_until"])
                                remaining_sec = (pause_until - datetime.now()).total_seconds()
                                remaining = f" ({remaining_sec/60:.0f} dk kaldı)"
                            except:
                                pass
                        st.error(f"🛡️ **KILL-SWITCH AKTİF:** Trading duraklatıldı{remaining}")
                    elif ks_status.get("paused_coins"):
                        st.warning(f"🛡️ Duraklatılmış coinler: {', '.join(ks_status['paused_coins'].keys())}")
            except:
                pass
    except Exception as e:
        pass  # Analytics henüz veri yoksa sessizce geç

    if st.button("Logları ve Pozisyonları Temizle (KALICI)"):
         db_clear_logs_and_positions()
         with _global_positions_lock:
             _GLOBAL_DATA_STORE["positions"] = {}
         if os.path.exists(LOG_TXT): os.remove(LOG_TXT)
         _rerun()
else:
    st.caption("Veritabanında henüz kayıtlı işlem yok.")

st.subheader("Son İşlemler (veritabanı)")
df_logs_ui = db_fetch_trade_logs(limit=200)
if not df_logs_ui.empty:
    df_logs_ui=df_logs_ui.sort_values("ts_tr", ascending=False)
    # ✅ Unique key ile zorla güncelleme
    st.dataframe(df_logs_ui[["ok","ts_tr","exchange","symbol","side","status","executed_qty","cumm_quote","avg_price","ref_price","slippage_pct","order_id","client_order_id","note"]],
                 use_container_width=True, hide_index=True, key=f"logs_{int(time.time()*1000) % 100000}")
    
    st.download_button("📥 TXT logu indir", data=open(LOG_TXT,"rb").read() if os.path.exists(LOG_TXT) else "".encode("utf-8"),
                       file_name="atlas_trader.log")
else:
    st.caption("Veritabanında henüz kayıtlı işlem yok.")

# Yenileme bilgilendirmesi (autorefresh artık sayfa başında)
with _global_positions_lock:
    has_open_positions = len(_GLOBAL_DATA_STORE["positions"]) > 0

if not use_websocket:
    dynamic_refresh_sec = 4 if has_open_positions else st.session_state.get("refresh_interval_sec", 10)
else:
    dynamic_refresh_sec = st.session_state.get("refresh_interval_sec", 10)

if not use_websocket and has_open_positions:
     st.caption(f"Aktif pozisyonunuz olduğu için yenileme sıklığı **{dynamic_refresh_sec} saniyeye** düşürüldü.")
elif not use_websocket and not has_open_positions:
     st.caption(f"WS kapalı. Yenileme sıklığı **{st.session_state.get('refresh_interval_sec', 10)} saniye**.")
elif use_websocket:
     st.caption("WS aktif. REST yenileme aralığı pasif.")

# ============================================================================
# ✅ v52 YENİ: CONFLUENCE DETAY KARTI
# ============================================================================
with st.expander("🎯 Skor Detay (Son Sinyal)", expanded=False):
    # Watchlist'teki sembolleri göster
    watchlist = st.session_state.get("watchlist", ["BTCUSDT"])
    ai_mode = st.session_state.get("ai_mode", "Score Engine (MTF)")
    
    if watchlist:
        # ✅ v53 FIX: Tüm semboller görünsün (5 limit kaldırıldı)
        # Çok fazla sembol varsa selectbox kullan, az varsa tabs
        if len(watchlist) > 8:
            # Selectbox ile sembol seçimi
            selected_symbol = st.selectbox(
                "Sembol Seç", 
                watchlist, 
                key="score_detail_symbol",
                help="Skor detayını görmek istediğiniz sembolü seçin"
            )
            symbols_to_show = [selected_symbol]
            use_tabs = False
        else:
            # Tabs ile göster
            symbols_to_show = watchlist
            use_tabs = True
        
        if use_tabs and len(symbols_to_show) > 1:
            tabs = st.tabs(symbols_to_show)
        else:
            tabs = [st.container()]
        
        for i, symbol in enumerate(symbols_to_show):
            with tabs[i] if use_tabs and len(symbols_to_show) > 1 else tabs[0]:
                
                # ✅ v53: Score Engine modunda farklı gösterim
                if ai_mode == "Score Engine (MTF)":
                    score_data = st.session_state.get(f"_score_result_{symbol}", {})
                    
                    if score_data:
                        score = score_data.get("score", 0)
                        action = score_data.get("action", "-")
                        reason = score_data.get("reason", "")
                        breakdown = score_data.get("breakdown", {})
                        raw_data = score_data.get("raw_data", {})
                        thresholds = score_data.get("thresholds", {})
                        
                        # Ana metrikler
                        # ✅ v95.3 FIX: Kullanıcının seçtiği eşikleri kullan (hardcoded 80 kaldırıldı)
                        enter_thr = thresholds.get("enter", st.session_state.get("score_enter", 60))
                        exit_thr = thresholds.get("exit", st.session_state.get("score_exit", 60))
                        
                        col1, col2, col3, col4 = st.columns(4)
                        
                        # ✅ v95.4: weak_offset artık UI'den ayarlanabilir
                        weak_offset = st.session_state.get("weak_offset", 15)
                        
                        with col1:
                            if score >= enter_thr:
                                st.metric("📊 Skor", f"{score}/100", delta="ENTER", delta_color="normal")
                            elif score >= exit_thr:
                                st.metric("📊 Skor", f"{score}/100", delta="HOLD", delta_color="off")
                            elif score >= exit_thr - weak_offset:
                                st.metric("📊 Skor", f"{score}/100", delta="WEAK", delta_color="inverse")
                            else:
                                st.metric("📊 Skor", f"{score}/100", delta="EXIT", delta_color="inverse")
                        
                        with col2:
                            action_emoji = {"ENTER": "🟢", "HOLD": "🟡", "WEAK_HOLD": "🟠", "EXIT": "🔴", "PANIC_EXIT": "⚠️"}.get(action, "⚪")
                            st.metric("📌 Aksiyon", f"{action_emoji} {action}")
                        
                        with col3:
                            enter_thr_display = thresholds.get("enter", st.session_state.get("score_enter", 60))
                            st.metric("🎯 ENTER Eşik", f"{enter_thr_display}")
                        
                        with col4:
                            exit_thr_display = thresholds.get("exit", st.session_state.get("score_exit", 60))
                            st.metric("🔴 EXIT Eşik", f"{exit_thr_display}")
                        
                        # Breakdown
                        st.markdown("---")
                        st.markdown("**📊 Skor Dağılımı (EMA+BOLL+RSI+Hacim+DMI/ADX)**")
                        
                        col1, col2, col3, col4, col5, col6 = st.columns(6)
                        with col1:
                            st.metric("📈 TREND", f"{breakdown.get('TREND', 0):.0f}")
                        with col2:
                            st.metric("💪 MOM", f"{breakdown.get('MOM', 0):.0f}")
                        with col3:
                            st.metric("📊 BB", f"{breakdown.get('BB', 0):.0f}")
                        with col4:
                            st.metric("📦 VOL", f"{breakdown.get('VOL', 0):.0f}")
                        with col5:
                            st.metric("🔥 REG", f"{breakdown.get('REG', 0):.0f}")
                        with col6:
                            st.metric("⚠️ RISK", f"-{breakdown.get('RISK', 0):.0f}")
                        
                        # Raw Data - TF bazında göster
                        st.markdown("---")
                        st.markdown("**📉 TF Verileri (RSI/ADX/DI)**")
                        col1, col2, col3 = st.columns(3)
                        
                        for tf, col in [("15m", col1), ("1h", col2), ("4h", col3)]:
                            with col:
                                tf_data = raw_data.get(tf, {})
                                rsi = tf_data.get("rsi", 0)
                                adx = tf_data.get("adx", 0)
                                pdi = tf_data.get("pdi", 0)
                                mdi = tf_data.get("mdi", 0)
                                
                                rsi_color = "🟢" if rsi >= 55 else ("🔴" if rsi <= 45 else "🟡")
                                di_status = "+" if pdi > mdi else "-"
                                
                                st.markdown(f"**{tf}**")
                                st.markdown(f"{rsi_color} RSI: {rsi:.1f}")
                                st.markdown(f"ADX: {adx:.1f} (DI{di_status})")
                        
                        # ✅ v45 NEW: RSI Divergence gösterimi
                        divergence = score_data.get("v45_divergence", {})
                        bearish_div = divergence.get("bearish", 0)
                        bullish_div = divergence.get("bullish", 0)
                        div_detail = divergence.get("detail", "")
                        
                        if bearish_div > 0 or bullish_div > 0:
                            st.markdown("---")
                            st.markdown("**📉 RSI Divergence (Öncü Gösterge)**")
                            div_col1, div_col2 = st.columns(2)
                            with div_col1:
                                if bearish_div > 0:
                                    st.error(f"⚠️ Bearish: {bearish_div:.0%}")
                                else:
                                    st.success("✅ Bearish: Yok")
                            with div_col2:
                                if bullish_div > 0:
                                    st.success(f"📈 Bullish: {bullish_div:.0%}")
                                else:
                                    st.info("📈 Bullish: Yok")
                            if div_detail:
                                st.caption(div_detail)
                        
                        # ✅ v45 NEW: Volume Spike gösterimi
                        vol_spike = score_data.get("v45_volume_spike", {})
                        has_spike = vol_spike.get("has_spike", False)
                        spike_ratio = vol_spike.get("spike_ratio", 1.0)
                        spike_direction = vol_spike.get("direction", "NEUTRAL")
                        spike_detail = vol_spike.get("detail", "")
                        
                        if has_spike:
                            st.markdown("---")
                            st.markdown("**📊 Volume Spike (Öncü Gösterge)**")
                            vs_col1, vs_col2 = st.columns(2)
                            with vs_col1:
                                st.metric("Hacim Oranı", f"{spike_ratio:.1f}x")
                            with vs_col2:
                                if spike_direction == "SELL_PRESSURE":
                                    st.error("🔴 SATIŞ BASKISI")
                                elif spike_direction == "BUY_PRESSURE":
                                    st.success("🟢 ALIŞ BASKISI")
                                else:
                                    st.info("⚪ NÖTR")
                            if spike_detail:
                                st.caption(spike_detail)
                        
                        # ✅ v45 NEW: Short-Term Momentum gösterimi
                        stm_data = score_data.get("v45_stm", {})
                        stm_mom = stm_data.get("momentum_pct", 0)
                        stm_dir = stm_data.get("direction", "FLAT")
                        stm_detail = stm_data.get("detail", "")
                        
                        if stm_dir != "FLAT":
                            st.markdown("---")
                            st.markdown("**📈 Kısa Vadeli Momentum (Öncü Gösterge)**")
                            stm_col1, stm_col2 = st.columns(2)
                            with stm_col1:
                                st.metric("Momentum", f"{stm_mom:+.1f}%")
                            with stm_col2:
                                if stm_dir == "STRONG_UP":
                                    st.success("🚀 GÜÇLÜ YÜKSELİŞ")
                                elif stm_dir == "UP":
                                    st.success("📈 Yükseliş")
                                elif stm_dir == "STRONG_DOWN":
                                    st.error("📉 GÜÇLÜ DÜŞÜŞ")
                                elif stm_dir == "DOWN":
                                    st.warning("⬇️ Düşüş")
                            if stm_detail:
                                st.caption(stm_detail)
                        
                        # ✅ v45 NEW: Candle Pattern gösterimi
                        candle_data = score_data.get("v45_candle", {})
                        candle_pattern = candle_data.get("pattern", "NONE")
                        candle_dir = candle_data.get("direction", "NEUTRAL")
                        candle_detail = candle_data.get("detail", "")
                        
                        if candle_pattern != "NONE":
                            st.markdown("---")
                            st.markdown("**🕯️ Mum Formasyonu (Öncü Gösterge)**")
                            candle_col1, candle_col2 = st.columns(2)
                            with candle_col1:
                                pattern_names = {
                                    "SHOOTING_STAR": "⭐ Shooting Star",
                                    "BEARISH_ENGULFING": "🔴 Bearish Engulfing",
                                    "HAMMER": "🔨 Hammer",
                                    "BULLISH_ENGULFING": "🟢 Bullish Engulfing",
                                    "DOJI": "✖️ Doji"
                                }
                                st.metric("Pattern", pattern_names.get(candle_pattern, candle_pattern))
                            with candle_col2:
                                if candle_dir == "BEARISH":
                                    st.error("📉 SATIŞ SİNYALİ")
                                elif candle_dir == "BULLISH":
                                    st.success("📈 ALIŞ SİNYALİ")
                                else:
                                    st.info("➡️ NÖTR")
                            if candle_detail:
                                st.caption(candle_detail)
                        
                        # ✅ v53.51 YENİ: "Neden BUY Olmadı?" Debug Paneli
                        # ✅ v95.2 GENİŞLETİLDİ: Her zaman göster (action != ENTER olduğunda)
                        debug_data = score_data.get("v53_debug", {})
                        if action != "ENTER":
                            st.markdown("---")
                            st.markdown("**🔍 Neden BUY Olmadı?**")
                            
                            # 1. Skor yetersiz mi?
                            enter_thr_actual = thresholds.get("enter", 60)
                            if score < enter_thr_actual:
                                st.warning(f"⚠️ SKOR YETERSİZ: {score} < {enter_thr_actual} (enter eşiği)")
                            
                            # 2. RSI Engelleri
                            if debug_data:
                                rsi_check = debug_data.get("rsi_check", {})
                                rsi_vals = debug_data.get("rsi_values", {})
                                rsi_thr = debug_data.get("rsi_thresholds", {})
                                momentum = debug_data.get("momentum", {})
                                
                                any_rsi_fail = not all([rsi_check.get("15m_ok", True), rsi_check.get("1h_ok", True), rsi_check.get("4h_ok", True)])
                                
                                if any_rsi_fail:
                                    rsi_issues = []
                                    if not rsi_check.get("15m_ok", True):
                                        rsi_issues.append(f"RSI_15m={rsi_vals.get('rsi_15m', '?')}<{rsi_thr.get('enter_15m_min', '?')}")
                                    if not rsi_check.get("1h_ok", True):
                                        rsi_issues.append(f"RSI_1h={rsi_vals.get('rsi_1h', '?')}<{rsi_thr.get('enter_1h_min', '?')}")
                                    if not rsi_check.get("4h_ok", True):
                                        rsi_issues.append(f"RSI_4h={rsi_vals.get('rsi_4h', '?')}<{rsi_thr.get('enter_4h_min', '?')}")
                                    st.error(f"🔴 RSI BLOCK: {', '.join(rsi_issues)}")
                                
                                # 3. Momentum Engeli
                                mom_dir_15m = momentum.get("dir_15m", 1)
                                mom_dir_1h = momentum.get("dir_1h", 1)
                                mom_aligned = (mom_dir_15m + mom_dir_1h) / 2
                                mom_filter = momentum.get("filter_enabled", False)
                                if mom_filter and mom_aligned <= -0.5:
                                    st.warning(f"⚠️ MOM_BLOCK: Momentum negatif (15m={mom_dir_15m:+.0f}, 1h={mom_dir_1h:+.0f})")
                            
                            # 4. MACD Rising Engeli (raw_data'dan)
                            raw_1h = raw_data.get("1h", {})
                            macd_hist_bps = raw_1h.get("macd_hist_bps", 0)
                            macd_hist_prev_bps = raw_1h.get("macd_hist_prev_bps", 0)
                            macd_rising_filter = st.session_state.get("macd_rising_filter", True)
                            if macd_rising_filter:
                                macd_ok = (macd_hist_bps > 0) and (macd_hist_bps > macd_hist_prev_bps)
                                if not macd_ok:
                                    st.error(f"🔴 MACD_BLOCK: Histogram düşüyor (Hist={macd_hist_bps:.2f}bps, Prev={macd_hist_prev_bps:.2f}bps)")
                            
                            # 5. Diğer BLOCK'lar (reason'dan)
                            if "DIV_BLOCK" in reason:
                                st.error("🔴 DIV_BLOCK: Bearish Divergence tespit edildi")
                            if "VOL_BLOCK" in reason:
                                st.error("🔴 VOL_BLOCK: Satış baskısı (hacim spike + kırmızı mum)")
                            if "STM_BLOCK" in reason:
                                st.error("🔴 STM_BLOCK: Kısa vadeli momentum düşüyor")
                            if "CANDLE_BLOCK" in reason or "CANDLE_v2_BLOCK" in reason:
                                st.error("🔴 CANDLE_BLOCK: Bearish mum formasyonu (ör: Shooting Star)")
                            
                            # 6. v45 verileri varsa ek bilgi
                            vol_spike = score_data.get("v45_volume_spike", {})
                            if vol_spike.get("direction") == "SELL_PRESSURE":
                                st.error(f"🔴 VOL_SPIKE: Satış baskısı ({vol_spike.get('spike_ratio', 1):.1f}x)")
                            
                            stm_data = score_data.get("v45_stm", {})
                            if stm_data.get("direction") in ["DOWN", "STRONG_DOWN"]:
                                st.warning(f"⚠️ STM: Kısa vadeli momentum {stm_data.get('direction')} ({stm_data.get('momentum_pct', 0):+.1f}%)")
                            
                            candle_data = score_data.get("v45_candle", {})
                            if candle_data.get("direction") == "BEARISH":
                                st.error(f"🔴 CANDLE: {candle_data.get('pattern', 'Bearish')} formasyonu")
                            
                            divergence = score_data.get("v45_divergence", {})
                            if divergence.get("bearish", 0) > 0.2:
                                st.error(f"🔴 DIV: Bearish Divergence ({divergence.get('bearish', 0):.0%})")
                        
                        # Sebep
                        if reason:
                            st.markdown("---")
                            st.info(f"📝 {reason}")
                    else:
                        st.info(f"⏳ {symbol} için henüz skor verisi yok...")
                
                # Eski Confluence gösterimi (AI-only veya ZigZag modları için)
                else:
                    conf_data = st.session_state.get(f"_confluence_data_{symbol}", {})
                    
                    if conf_data and time.time() - conf_data.get("timestamp", 0) < 300:
                        score = conf_data.get("score", 0)
                        action = conf_data.get("action", "-")
                        size_mult = conf_data.get("size_mult", 0)
                        breakdown = conf_data.get("breakdown", {})
                        confidence = conf_data.get("confidence", {})
                        
                        # Ana metrikler
                        # ✅ v95.4 FIX: Tüm eşikler artık UI'den ayarlanabilir
                        min_buy = st.session_state.get("min_buy_score", 70)
                        entry_offset = st.session_state.get("entry_offset", 10)
                        strong_entry_threshold = st.session_state.get("strong_entry_threshold", 90)
                        
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            if score >= strong_entry_threshold:
                                st.metric("📊 Final Skor", f"{score}/100", delta="STRONG", delta_color="normal")
                            elif score >= min_buy + entry_offset:
                                st.metric("📊 Final Skor", f"{score}/100", delta="ENTRY", delta_color="normal")
                            elif score >= min_buy:
                                st.metric("📊 Final Skor", f"{score}/100", delta="WEAK", delta_color="off")
                            else:
                                st.metric("📊 Final Skor", f"{score}/100", delta="HOLD", delta_color="inverse")
                        
                        with col2:
                            orig_score = confidence.get("original_score", score)
                            st.metric("📈 Base Skor", f"{orig_score}/100")
                        
                        with col3:
                            mult = confidence.get("multiplier", 1.0)
                            delta_pct = (mult - 1) * 100
                            delta_str = f"{delta_pct:+.0f}%" if delta_pct != 0 else "0%"
                            st.metric("🎯 Confidence", f"{mult:.2f}x", delta=delta_str)
                        
                        with col4:
                            st.metric("📦 Pozisyon", f"{size_mult:.1f}x")
                        
                        # Breakdown
                        st.markdown("---")
                        st.markdown("**📊 Skor Dağılımı**")
                        
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            ai_score = breakdown.get("ai", 0)
                            st.metric("🤖 AI", f"{ai_score}")
                        with col2:
                            regime_score = breakdown.get("regime", 0)
                            st.metric("🐂 Regime", f"{regime_score}")
                        with col3:
                            smc_score = breakdown.get("smc", 0)
                            st.metric("🧠 SMC", f"{smc_score}")
                        with col4:
                            sent_score = breakdown.get("sentiment", 0)
                            st.metric("📈 Sentiment", f"{sent_score}")
                        
                        # Confidence detayları
                        conf_reasons = confidence.get("reasons", [])
                        if conf_reasons:
                            st.markdown("---")
                            st.markdown("**🎯 Confidence Faktörleri**")
                            reasons_text = " | ".join(conf_reasons) if conf_reasons else "Nötr"
                            st.info(reasons_text)
                    else:
                        st.info(f"⏳ {symbol} için henüz confluence verisi yok. Sinyal bekleyin...")

# ============================================================================
# ✅ v51: GÖSTERGE AÇIKLAMALARI (Sayfa Sonu) - v45 Updated
# ============================================================================
with st.expander("📖 Gösterge Açıklamaları", expanded=False):
    
    # Tab'lar ile organize et
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Score Engine", "🔮 Leading Göstergeler", "🧠 SMC/Rejim", "📈 Diğer"])
    
    with tab1:
        st.markdown("""
### 📊 SCORE ENGINE (MTF) - Ana Göstergeler

Score Engine, 6 alt skorun ağırlıklı ortalamasıdır (0-100 arası):

| Skor | Ağırlık | Açıklama | Hesaplama |
|------|---------|----------|-----------|
| **TREND** | %25 | EMA yönü ve hizalaması | EMA8 > EMA21 > EMA50 |
| **MOM** | %20 | RSI momentum | RSI 30-70 arası optimal |
| **BB** | %15 | Bollinger Band pozisyonu | Alt banda yakınlık = bullish |
| **VOL** | %15 | Hacim gücü | Ortalama üstü hacim |
| **REG** | %15 | DMI/ADX rejim | ADX>25 + DI+ > DI- |
| **RISK** | %10 | Risk durumu | Volatilite ve DD kontrolü |

---

### 🚦 AKSİYON EŞİKLERİ

| Skor Aralığı | Aksiyon | Açıklama |
|--------------|---------|----------|
| **≥80** | 🟢 ENTER | Güçlü alım sinyali |
| **65-79** | 🟡 HOLD | Pozisyon tut, bekle |
| **50-64** | ⚪ WEAK_HOLD | Zayıf tutma |
| **≤40** | 🔴 EXIT | Çıkış sinyali |
| **≤25** | 🔴🔴 PANIC_EXIT | Acil çıkış |

---

### 📈 RSI KOŞULLARI (ENTER için)

| Timeframe | Min RSI | Açıklama |
|-----------|---------|----------|
| 15m | ≥50 | Kısa vadeli momentum |
| 1h | ≥65 | **En kritik** - 1 saatlik trend |
| 4h | ≥55 | Uzun vadeli destek |

> 💡 **Not:** RSI 1h min 65 = En önemli parametre (backtest sonucu)
        """)
    
    with tab2:
        st.markdown("""
### 🔮 v45 LEADING (ÖNCÜ) GÖSTERGELER

Leading göstergeler, fiyat hareketinden **ÖNCE** sinyal verir.
ENTER koşulları sağlansa bile bu göstergeler block edebilir.

---

### 1️⃣ RSI DIVERGENCE

| Durum | Açıklama | Aksiyon |
|-------|----------|---------|
| ⚠️ **Bearish Div** | Fiyat↑ ama RSI↓ | 🚫 ENTER engelle |
| 📈 **Bullish Div** | Fiyat↓ ama RSI↑ | ℹ️ Bilgi (engel yok) |

**Parametreler:**
- Lookback: 10 bar (1h TF)
- Min Güç: %20

---

### 2️⃣ VOLUME SPIKE

| Durum | Açıklama | Aksiyon |
|-------|----------|---------|
| 🔴 **Satış Baskısı** | Spike + Kırmızı mum | 🚫 ENTER engelle |
| 🟢 **Alış Baskısı** | Spike + Yeşil mum | ℹ️ Bilgi (engel yok) |
| ⚪ **Nötr Spike** | Spike + Doji | ℹ️ Bilgi |

**Parametreler:**
- Threshold: 2.0x (ortalamanın 2 katı)
- Lookback: 20 bar (15m TF)

---

### 3️⃣ SHORT-TERM MOMENTUM (STM)

| Değer | Durum | Aksiyon |
|-------|-------|---------|
| ≤ -2% | 📉 Düşüş / 📉📉 Güçlü Düşüş | 🚫 ENTER engelle |
| -2% ile +1% | ➡️ Yatay | ✅ OK |
| ≥ +1% | 📈 Yükseliş / 🚀 Güçlü | ✅ OK |

**Parametreler:**
- Lookback: 5 bar (15m TF = 75 dakika)
- Düşüş Eşiği: -2.0%

---

### 4️⃣ CANDLE PATTERNS

| Pattern | Yön | Aksiyon |
|---------|-----|---------|
| ⭐ **Shooting Star** | BEARISH | 🚫 ENTER engelle |
| 🔴 **Bearish Engulfing** | BEARISH | 🚫 ENTER engelle |
| 🔨 **Hammer** | BULLISH | ℹ️ Bilgi |
| 🟢 **Bullish Engulfing** | BULLISH | ℹ️ Bilgi |
| ✖️ **Doji** | NEUTRAL | ℹ️ Bilgi |

**Timeframe:** 1h (daha güvenilir)

---

### 🔮 SHADOW TRADING

Shadow Trading, block kararlarının doğruluğunu ölçer.

| Sonuç | Anlam | Block Değerlendirmesi |
|-------|-------|----------------------|
| **LOSER** | Fiyat SL'e ulaştı | ✅ Block DOĞRU karar |
| **WINNER** | Fiyat TP'ye ulaştı | ❌ Fırsat kaçırıldı |
| **TIMEOUT** | 48 saat geçti | ⚪ Belirsiz |

**Doğruluk Yorumu:**
- 🟢 > %65 → Block iyi çalışıyor
- 🟡 %50-65 → Eşik gevşetilebilir
- 🔴 < %50 → Çok fazla fırsat kaçırılıyor
        """)
    
    with tab3:
        st.markdown("""
### 🧠 SMC (Smart Money Concepts)

| Sembol | Açıklama | Yön |
|--------|----------|-----|
| 🔺BOS | Bullish BOS (Yapı yukarı kırıldı) | 🟢 BUY |
| 🔻BOS | Bearish BOS (Yapı aşağı kırıldı) | 🔴 SELL |
| 🟦OB | Bullish Order Block (Demand zone) | 🟢 BUY |
| 🟧OB | Bearish Order Block (Supply zone) | 🔴 SELL |
| 💧⬆️ | Low Sweep (Dip likidite avı) | 🟢 BUY |
| 💧⬇️ | High Sweep (Tepe likidite avı) | 🔴 SELL |
| (X/3) | Aktif formasyon sayısı | - |

---

### 📊 REJİM/TREND

| Sembol | Açıklama | Yön |
|--------|----------|-----|
| 🐂 | Bullish rejim (EMA8>EMA21 + DI+>DI-) | 🟢 BUY |
| 🐻 | Bearish rejim (EMA8<EMA21 + DI->DI+) | 🔴 SELL |
| 📊 | Range rejim (ADX≤25 veya çelişki) | ⚪ NÖTR |
| 🟢 | Pozitif MTF trend | 🟢 BUY |
| 🔴 | Negatif MTF trend | 🔴 SELL |

---

### 🚫 ENTER BLOCK HİYERARŞİSİ

Block'lar sırasıyla kontrol edilir. İlk tetiklenen engeller:

```
1. MOM_BLOCK     → RSI 15m+1h düşüyor (Aligned ≤ -0.5)
2. DIV_BLOCK     → Bearish Divergence ≥%20
3. VOL_BLOCK     → Satış Baskısı (Spike+Kırmızı)
4. STM_BLOCK     → Son 5 bar ≤-2% düşüş
5. CANDLE_BLOCK  → Shooting Star / Bearish Engulfing
6. ✅ ENTER      → Tüm kontroller geçti
```
        """)
    
    with tab4:
        st.markdown("""
### 💹 SENTIMENT

Format: `🟢🟢+60` = [Funding][OI][Skor]

| Görünüm | Funding | OI | Yorum | Yön |
|---------|---------|-----|-------|-----|
| 🟢🟢+60 | Pozitif | Artıyor | ✅ Güçlü Bullish | 🟢 BUY |
| 🟢🔴+20 | Pozitif | Azalıyor | ⚠️ Karışık | ⚪ NÖTR |
| 🔴🟢-10 | Negatif | Artıyor | ⚠️ Karışık | ⚪ NÖTR |
| 🔴🔴-50 | Negatif | Azalıyor | ❌ Güçlü Bearish | 🔴 SELL |

---

### 🤖 AI P_UP (Eski Mod)

| Değer | Anlam | Yön |
|-------|-------|-----|
| P_UP ≥ 0.85 | Güçlü yükseliş olasılığı | 🟢 BUY |
| P_UP ≥ 0.65 | Orta yükseliş olasılığı | 🟢 BUY |
| P_UP ≤ 0.35 | Orta düşüş olasılığı | 🔴 SELL |
| P_UP ≤ 0.15 | Güçlü düşüş olasılığı | 🔴 SELL |

---

### 📊 WATCHLIST SÜTUNLARI

| Sütun | Açıklama | Örnek |
|-------|----------|-------|
| **Skor** | Score Engine skoru + aksiyon | 🟢85 |
| **RSI** | 15m/1h/4h RSI değerleri | 62/71/68 |
| **Div** | RSI Divergence | ⚠️ B:35% |
| **Vol** | Volume Spike | 🔴 2.5x |
| **STM** | Short-Term Momentum | 📉 -2.3% |
| **🕯️** | Candle Pattern | ⭐ |
| **Rejim/ADX** | Trend rejimi ve ADX | 🐂 32 |
| **MTF** | Multi-timeframe trend | 🟢/🔴 |
        """)
    
    # Özet Kutusu
    st.markdown("---")
    st.info("""
    **🎯 ÖZET - En Önemli Parametreler:**
    
    1. **RSI 1h Min = 65** → En kritik ENTER koşulu
    2. **Score ≥ 80** → ENTER için minimum skor
    3. **Leading Göstergeler** → Bearish sinyal = ENTER engelle
    4. **Shadow Trading** → Block doğruluğunu ölç, parametreleri ayarla
    """)

