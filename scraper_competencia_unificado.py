#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scraper de competencia — UNIFICADO (Pinturerías) ✅

Sitios incluidos (6):
  - Pinturerías Mercurio — https://pintureriasmercurio.com.ar/
  - A Todo Color — https://atodocolor.com.ar/
  - Santa Fe Pinturas — https://santafepinturas.com.ar/
  - Universo — https://www.tiendauniverso.com.ar/ (VTEX)
  - Pinturerías Rex — https://somosrex.com/ (Magento-like)
  - Pinturerías Cañada — https://xn--caadapinturerias-7tb.com.ar/ (Odoo)

Características clave:
  - Respeta robots.txt por dominio + verificación DNS (omite sitio si no resuelve)
  - User-Agent realista, timezone AR, cierre automático de cookies
  - Mercurio: intenta “400 por página”, selectores reforzados y reintentos
  - Universo: botón “Mostrar más” (VTEX)
  - Exporta CSV y (opcional) XLSX con formatos y hoja "Resumen"
  - Comparativos automáticos: min_site/min_price/gaps; y comparativo de par con `--pair-sites A B`
  - Diagnóstico: `--debug` (HTML + screenshot) y `--visible` (headless OFF)
  - Descubrimiento opcional de categorías: `--all` (+ `--max-categories`)

──────────────────────────────────────────────────────────────────────────────
USO RÁPIDO (EJEMPLOS)
──────────────────────────────────────────────────────────────────────────────
# Todos los sitios + categorías detectadas
python scraper_competencia_unificado.py \
  --sites all \
  --all --max-categories 50 \
  --out precios_competencia.csv --xlsx

# Validar Mercurio (navegador visible + debug de HTML/PNG)
python scraper_competencia_unificado.py \
  --sites mercurio \
  --out mercurio.csv --xlsx \
  --visible --debug

# Comparativo directo entre dos sitios (p. ej. Mercurio vs Universo)
python scraper_competencia_unificado.py \
  --sites mercurio universo \
  --out comparativo_mu.csv --xlsx \
  --pair-sites mercurio universo

# Filtrar por categorías (palabras en la URL) usando las preconfiguradas
python scraper_competencia_unificado.py \
  --sites mercurio atodocolor \
  --categorias latex-interior impermeabilizantes \
  --out precios_filtrados.csv --xlsx

──────────────────────────────────────────────────────────────────────────────
PARÁMETROS DISPONIBLES
──────────────────────────────────────────────────────────────────────────────
--sites            Lista de sitios a scrapear. Acepta claves definidas en SITE_CONFIGS
                   o la palabra especial **all** para incluirlos a todos.
--categorias       (Opcional) Palabras a buscar en las URLs de categoría. Si no se indica,
                   recorre las categorías preconfiguradas (o las descubiertas si usás --all).
--out              (Opcional) Ruta/nombre del CSV de salida. Default: precios_competencia_YYYYMMDD.csv
--xlsx             (Flag) Además del CSV, exporta un XLSX con formatos y hoja "Resumen".
--xlsx-path        (Opcional) Ruta/nombre del XLSX. Si no se indica, usa el de --out con .xlsx.
--all              (Flag) Activa **descubrimiento de categorías** navegando el home del sitio.
--max-categories   (Opcional) Límite de categorías detectadas al usar --all (default: 30).
--pair-sites A B   (Opcional) Calcula comparativo directo A↔B (precios y brechas por KVI).
--debug            (Flag) Guarda HTML y screenshots por categoría en ./debug/.
--visible          (Flag) Abre el navegador visible (headless OFF) para diagnóstico.

──────────────────────────────────────────────────────────────────────────────
CAMPOS EN LA SALIDA
──────────────────────────────────────────────────────────────────────────────
CSV base: site, category, url, product_name, brand, unit, qty, price, was_price,
          price_currency, detected_at, selector_used
Campos extra: litros, litros_pack (1/4/10/18/20), hint, kvi_key,
              min_site, min_price, gap_vs_min, gap_vs_min_pct, is_min
Si --pair-sites: pair_A, pair_B, pair_A_price, pair_B_price, pair_diff_abs, pair_diff_pct

──────────────────────────────────────────────────────────────────────────────
CÓMO AGREGAR UN NUEVO SITIO (GUÍA RÁPIDA)
──────────────────────────────────────────────────────────────────────────────
1) Crear una entrada en SITE_CONFIGS
------------------------------------
SITE_CONFIGS['mi_sitio'] = SiteConfig(
    key='mi_sitio',
    base='https://ejemplo.com/',
    category_urls=[
        'https://ejemplo.com/pinturas/interior/',
        'https://ejemplo.com/pinturas/exterior/'
    ],
    item_selectors=[ 'li.product', 'article.product', 'div.product', 'article', 'li' ],
    name_selectors=[ 'h3 a', 'h2 a', '.product-title a', 'h3', 'h2' ],
    price_selectors=[ 'span.price', 'bdi', '.product-price', 'span[class*="price"]' ],
    was_price_selectors=[ 'del', '.old-price', '.regular-price' ],
    next_page_selectors=[ 'a[rel=next]', 'a.next' ],
    js_scroll=True,
    wait_selector=None
)

Tips por plataforma:
- **WooCommerce/WordPress**: li.product, article.product, h2/h3, span.price/bdi.
- **PrestaShop**: article.product-miniature, .product-title a, .price.
- **VTEX**: div/section *product-summary*, sellingPrice/listPrice; botón “Mostrar más”.
- **Magento**: li.product-item, a.product-item-link, .price-final_price .price.
- **Odoo**: div.o_wsale_product_information, h6/h5 a, .oe_currency_value.

2) (Opcional) Acciones post-carga
---------------------------------
Si el sitio necesita clicks extra (cerrar cookies, “400 por página”, etc.),
agregar lógica en la función **site_post_load(...)** usando `if cfg.key == 'mi_sitio': ...`.

3) (Opcional) Descubrimiento de categorías
-----------------------------------------
La función **discover_category_urls(...)** recorre los links del home y arma una lista
con rutas típicas de categorías. Si tu sitio tiene un menú particular, podés agregar
palabras clave a `keywords` o lógica específica para `mi_sitio`.

4) Probar y ajustar
-------------------
Ejecutar con `--visible --debug` para guardar HTML/PNG y verificar selectores.
Si no aparecen productos, inspeccionar ./debug/*.html para ajustar `item_selectors`,
`name_selectors` y `price_selectors`.

5) Marcas y comparables
-----------------------
Si el nuevo sitio usa marcas distintas o naming no estándar, sumar tokens a
`KVI_HINTS` o adaptar `extract_hint(...)` para mejorar el agrupamiento `kvi_key`.

──────────────────────────────────────────────────────────────────────────────
CÓMO AGREGAR NUEVAS CATEGORÍAS
──────────────────────────────────────────────────────────────────────────────
- **Rápido**: añadir URLs en `category_urls` del sitio en SITE_CONFIGS.
- **Automático**: usar `--all` para que el script descubra categorías desde el home
  (limitadas por `--max-categories`).
- **Filtro**: usar `--categorias` con palabras que existan en la URL (ej.: `latex`,
  `impermeabilizantes`, `exterior`).

──────────────────────────────────────────────────────────────────────────────
RESOLUCIÓN DE PROBLEMAS
──────────────────────────────────────────────────────────────────────────────
- *DNS no resuelve / sitio caído*: el script omite el sitio y continúa. Ver consola.
- *Robots bloquea*: ver mensaje `[robots]` y evaluar whitelist del dominio.
- *0 productos*: usar `--visible --debug`, revisar HTML/PNG, ajustar selectores o
  aumentar scroll/esperas en `paginate_and_scrape(...)`.
- *Excel TZ error*: ya se exporta sin timezone (AR local). Ver requirements.

──────────────────────────────────────────────────────────────────────────────
REQUISITOS E INSTALACIÓN
──────────────────────────────────────────────────────────────────────────────
python -m venv .venv
# Activar venv y luego:
pip install --upgrade pip
pip install playwright pandas httpx pydantic openpyxl
playwright install chromium

"""
from __future__ import annotations
import asyncio
import csv
import dataclasses
import os
import re
import socket
import sys
import unicodedata
from datetime import datetime
import math
from typing import List, Dict, Optional, Tuple

import httpx
import pandas as pd
from pydantic import BaseModel, Field
from urllib.parse import urljoin, urlparse
from urllib import robotparser

from playwright.async_api import async_playwright, Page

# ------------------------------
# Utilidades
# ------------------------------

PRICE_RE = re.compile(r"\$\s*([0-9]{1,3}(?:[\.,\s][0-9]{3})*(?:[\.,][0-9]{2})?|[0-9]+)")
QTY_RE = re.compile(r"(?:(\d{1,3}[\.,]?\d*)\s*(?:l|lts?|litros|kg|kilos|gr|g|ml|m\.?l\.?))|(?:x\s*(\d{1,3}[\.,]?\d*)\s*$)", re.IGNORECASE)

UNIT_MAP = {
    'l': 'L', 'lt': 'L', 'lts': 'L', 'litro': 'L', 'litros': 'L',
    'kg': 'KG', 'kilo': 'KG', 'kilos': 'KG',
    'gr': 'G', 'g': 'G', 'ml': 'ML', 'm.l': 'ML'
}

KVI_HINTS = [
    'CONSTRUCTOR','ALBALATEX','ULTRALAVABLE','RECU','RECUPLAST','DECORCRYL','LOXON','SATINOL','KEM','ALBALUX','Z10','RINDEMAX','PLAVICON','PLAVIPINT','REVEAR'
]
STOPWORDS = set('LATEX INTERIOR EXTERIOR MATE SATINADO BRILLANTE BLANCO NEGRO COLOR PINTURA PINTURAS PINTURERIA PARED PAREDES BASE SELLADOR IMPERMEABILIZANTE IMPERMEABILIZANTES ANTIOXIDO ANTIOXIDO/S FONDO AL AGUA ESMALTE ESMALTES PREMIUM PROFESIONAL PACK PRESENTACION X L LTS LT LITRO LITROS TODO LINEA CLASICO STANDARD'.split())


def norm_whitespace(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def remove_accents_upper(s: str) -> str:
    if not s:
        return ''
    nf = unicodedata.normalize('NFKD', s)
    return ''.join(c for c in nf if not unicodedata.combining(c)).upper()


def parse_price(txt: str) -> Optional[float]:
    if not txt:
        return None
    m = PRICE_RE.search(txt.replace("\xa0", " "))
    if not m:
        return None
    raw = m.group(1)
    raw = raw.replace(".", "").replace(",", ".").replace(" ", "")
    try:
        return float(raw)
    except ValueError:
        return None


def parse_qty_unit(name: str) -> Tuple[Optional[str], Optional[float]]:
    if not name:
        return None, None
    m = QTY_RE.search(name)
    if not m:
        return None, None
    val = m.group(1) or m.group(2)
    unit = None
    lname = name.lower()
    if any(u in lname for u in ["litro", "litros", " l ", " lts", " lt "]):
        unit = 'L'
    elif any(u in lname for u in ["kg", "kilo", "kilos"]):
        unit = 'KG'
    elif 'ml' in lname:
        unit = 'ML'
    try:
        qty = float(val.replace(',', '.'))
    except Exception:
        qty = None
    return unit, qty


def extract_hint(name: str) -> str:
    u = remove_accents_upper(name)
    for t in KVI_HINTS:
        if t in u:
            return t
    tokens = re.findall(r"[A-Z0-9]+", u)
    for tok in tokens:
        if tok not in STOPWORDS and len(tok) > 3:
            return tok
    return ''

# ------------------------------
# Configuración por sitio
# ------------------------------

@dataclasses.dataclass
class SiteConfig:
    key: str
    base: str
    category_urls: List[str]
    item_selectors: List[str]
    name_selectors: List[str]
    price_selectors: List[str]
    was_price_selectors: List[str]
    next_page_selectors: List[str]
    js_scroll: bool = True
    wait_selector: Optional[str] = None


SITE_CONFIGS: Dict[str, SiteConfig] = {
    # Mercurio (WordPress/Woo — reforzado)
    'mercurio': SiteConfig(
        key='mercurio',
        base='https://pintureriasmercurio.com.ar/',
        category_urls=[
            'https://pintureriasmercurio.com.ar/pinturas/',
            'https://pintureriasmercurio.com.ar/pinturas/interior/',
            'https://pintureriasmercurio.com.ar/pinturas/exterior/',
            'https://pintureriasmercurio.com.ar/prep.-de-superficies/',
            'https://pintureriasmercurio.com.ar/madera/',
            'https://pintureriasmercurio.com.ar/aerosoles/'
        ],
        item_selectors=[
            'li.product', 'article.product', 'div.product',
            'div.card', 'div:has(h3)', 'div:has(h4)'
        ],
        name_selectors=['h3 a','h3','h4 a','h4','.product-title a','.title a','a[title]'],
        price_selectors=['span.price','bdi','.product-price','div:has(> del) + *','*:text("$")'],
        was_price_selectors=['del','.old-price','.regular-price'],
        next_page_selectors=['a[rel=next]','a.next','li.next a'],
        js_scroll=True,
        wait_selector=None
    ),
    # A Todo Color (PrestaShop)
    'atodocolor': SiteConfig(
        key='atodocolor',
        base='https://atodocolor.com.ar/',
        category_urls=[
            'https://atodocolor.com.ar/12-latex-interior',
            'https://atodocolor.com.ar/13-latex-exterior',
            'https://atodocolor.com.ar/18-revestimientos-texturados',
            'https://atodocolor.com.ar/8-preparacion-de-superficies',
            'https://atodocolor.com.ar/13-esmaltes'
        ],
        item_selectors=['article.product-miniature','div.product-miniature','article','li.ajax_block_product'],
        name_selectors=['h2 a','.product-title a','h3 a'],
        price_selectors=['.price','.product-price .price','span.price'],
        was_price_selectors=['.regular-price','del','.discount-percentage'],
        next_page_selectors=['a[rel=next]','a.next','li.pagination-next a']
    ),
    # Santa Fe Pinturas (Woo genérico)
    'santafepinturas': SiteConfig(
        key='santafepinturas',
        base='https://santafepinturas.com.ar/',
        category_urls=[
            'https://santafepinturas.com.ar/categoria-producto/latex-interior/',
            'https://santafepinturas.com.ar/categoria-producto/latex-exterior/',
            'https://santafepinturas.com.ar/categoria-producto/impermeabilizantes/',
            'https://santafepinturas.com.ar/categoria-producto/esmaltes/'
        ],
        item_selectors=['li.product','div.product','article.product','div.card','article'],
        name_selectors=['h2.woocommerce-loop-product__title','h3 a','.product-title a','h2 a'],
        price_selectors=['span.price','bdi','.price'],
        was_price_selectors=['del','span.woocommerce-Price-amount.amount del'],
        next_page_selectors=['a.next','a[rel=next]']
    ),
}

# Universo (VTEX)
SITE_CONFIGS['universo'] = SiteConfig(
    key='universo',
    base='https://www.tiendauniverso.com.ar/',
    category_urls=['https://www.tiendauniverso.com.ar/pinturas'],
    item_selectors=['section[class*="product-summary"]','div[class*="vtex-product-summary-2-x-container"]','article','li','div.product'],
    name_selectors=['h3','span[class*="productBrand"]','a[title]'],
    price_selectors=['span[class*="sellingPrice"]','span[class*="price"]','bdi','.price'],
    was_price_selectors=['span[class*="listPrice"]','del','.old-price'],
    next_page_selectors=[],
    js_scroll=True,
    wait_selector=None
)

# Rex (Magento-like)
SITE_CONFIGS['rex'] = SiteConfig(
    key='rex',
    base='https://somosrex.com/',
    category_urls=['https://somosrex.com/pinturas-y-accesorios.html'],
    item_selectors=['li.product-item','div.product-item-info','div.product-item','article','li'],
    name_selectors=['strong.product-item-name a','a.product-item-link','h2 a','h3'],
    price_selectors=['span.special-price .price','span.price-final_price .price','span.price'],
    was_price_selectors=['span.old-price .price','del','.old-price'],
    next_page_selectors=['a.action.next','a[title="Siguiente"]']
)

# Cañada (Odoo)
SITE_CONFIGS['canada'] = SiteConfig(
    key='canada',
    base='https://odoo.xn--caadapinturerias-7tb.com.ar/',
    category_urls=['https://odoo.xn--caadapinturerias-7tb.com.ar/shop'],
    item_selectors=['div.o_wsale_product_information','div.oe_product','article','li'],
    name_selectors=['h6 a','h5 a','a.o_wsale_product_information_text','h6','h5'],
    price_selectors=['div.product_price','span.oe_currency_value','bdi','span.price'],
    was_price_selectors=['span.text-danger','del','span.oe_price_h4'],
    next_page_selectors=['a[aria-label="Next"]','li.page-item.next a']
)

# ------------------------------
# Robots.txt y red
# ------------------------------

async def allowed_by_robots(url: str, user_agent: str = 'CompetenciaBot/1.0 (+pricing)') -> bool:
    domain = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
    robots_url = urljoin(domain, '/robots.txt')
    rp = robotparser.RobotFileParser()
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(robots_url)
            if r.status_code >= 400:
                return True
            rp.parse(r.text.splitlines())
    except Exception:
        return True
    return rp.can_fetch(user_agent, url)


def dns_resuelve(host: str) -> bool:
    try:
        socket.gethostbyname(host)
        return True
    except Exception:
        return False

# ------------------------------
# Descubrimiento de categorías (stub para --all)
# ------------------------------

async def discover_category_urls(play, cfg: SiteConfig, max_categories: int = 30) -> List[str]:
    """Descubre categorías navegables dentro del mismo dominio.
    Heurísticas por CMS: Woo/VTEX/Magento/Odoo. Limita a max_categories.
    """
    base = cfg.base
    host = urlparse(base).netloc
    if not dns_resuelve(host):
        return list(cfg.category_urls)
    urls: list[str] = []
    seen = set()
    keywords = [
        'categoria-producto','product-category','/shop/category','/shop',
        '/pinturas','/pintura','/interior','/exterior','esmalte','impermeabil','madera','aerosol','latex','revest','piscina'
    ]
    bad = ['#','javascript:','mailto:','tel:','whatsapp','/cart','/login','/account','/checkout','/product/','/p/','/sku','/detalle','/detalles','/item','/buscar','/search','/blog','/contact']
    try:
        browser = await play.chromium.launch(headless=True, args=['--no-sandbox'])
        ctx = await browser.new_context(
            locale='es-AR', timezone_id='America/Argentina/Buenos_Aires',
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
        )
        page = await ctx.new_page()
        await page.goto(base, wait_until='domcontentloaded', timeout=45000)
        hrefs = await page.eval_on_selector_all('a[href]', 'els => els.map(a => a.getAttribute("href"))')
        for h in hrefs:
            if not h:
                continue
            if any(b in h for b in bad):
                continue
            if h.startswith('http'):
                u = h
            else:
                u = urljoin(base, h)
            pu = urlparse(u)
            if pu.netloc != host:
                continue
            path = pu.path.lower()
            if any(k in path for k in keywords):
                if u not in seen:
                    seen.add(u)
                    urls.append(u)
            if len(urls) >= max_categories:
                break
    except Exception:
        pass
    finally:
        try:
            await ctx.close()
            await browser.close()
        except Exception:
            pass
    return urls or list(cfg.category_urls)

# ------------------------------
# Core scraping
# ------------------------------

class ScrapedItem(BaseModel):
    site: str
    category: str
    url: str
    product_name: str
    brand: Optional[str] = None
    package: Optional[str] = None
    unit: Optional[str] = None
    qty: Optional[float] = None
    price: Optional[float] = None
    price_currency: str = 'ARS'
    was_price: Optional[float] = None
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    selector_used: Optional[str] = None


async def site_post_load(page: Page, cfg: SiteConfig) -> None:
    """Acciones específicas por sitio tras el goto."""
    # Cerrar banner de cookies
    try:
        for sel in ['button:has-text("Aceptar")','button:has-text("Acepto")','text=Aceptar','text=ACEPTAR']:
            btn = await page.query_selector(sel)
            if btn:
                await btn.click()
                await page.wait_for_timeout(500)
                break
    except Exception:
        pass

    # Mercurio: intentar "400" por página
    try:
        if cfg.key == 'mercurio':
            for sel in ['text="400"','a:has-text("400")','button:has-text("400")','li:has-text("400")']:
                opt = await page.query_selector(sel)
                if opt:
                    await opt.click()
                    await page.wait_for_timeout(700)
                    break
    except Exception:
        pass


async def extract_items_from_page(page: Page, cfg: SiteConfig, category: str, url: str) -> List[ScrapedItem]:
    items: List[ScrapedItem] = []
    # Intentar encontrar tarjetas con varios selectores
    chosen_sel = None
    item_handles = []
    for sel in cfg.item_selectors:
        try:
            found = await page.query_selector_all(sel)
        except Exception:
            found = []
        if found:
            item_handles = found
            chosen_sel = sel
            break
    if not item_handles:
        item_handles = await page.query_selector_all("*:has-text('$')")
        chosen_sel = "*:has-text('$')"

    for el in item_handles:
        raw_html = await el.inner_text()
        name = None
        price = None
        was_price = None
        product_link = None

        # Link del producto
        try:
            a = await el.query_selector('a[href*="/p"], a.product-item-link, a[href*="/shop/product/"], a[href]')
            if a:
                href = await a.get_attribute('href')
                if href and href.startswith('http'):
                    product_link = href
                elif href:
                    product_link = urljoin(cfg.base, href)
        except Exception:
            pass

        # Nombre
        for s in cfg.name_selectors:
            try:
                n = await el.query_selector(s)
                if n:
                    name = await n.inner_text()
                    if name:
                        break
            except Exception:
                pass
        if not name:
            lines = [x.strip() for x in raw_html.splitlines() if x.strip()]
            if lines:
                name = lines[0]

        # Precio actual
        for s in cfg.price_selectors:
            try:
                p = await el.query_selector(s)
                if p:
                    price = parse_price(await p.inner_text())
                    if price:
                        break
            except Exception:
                pass
        if not price:
            price = parse_price(raw_html)

        # Precio tachado
        for s in cfg.was_price_selectors:
            try:
                w = await el.query_selector(s)
                if w:
                    was_price = parse_price(await w.inner_text())
                    if was_price:
                        break
            except Exception:
                pass

        if not name or not price:
            continue

        unit, qty = parse_qty_unit(name)
        # Marca heurística
        brand = None
        if name:
            u = remove_accents_upper(name)
            for b in ['ALBA','ALBALATEX','RECUPLAST','TERSUAVE','PLAVICON','PLAVIPINT','CETOL','COLORIN','REVEAR','SHERWIN','SINTEPLAST']:
                if b in u:
                    brand = b
                    break

        items.append(ScrapedItem(
            site=cfg.key,
            category=category,
            url=product_link or url,
            product_name=norm_whitespace(name),
            brand=brand,
            package=None,
            unit=unit,
            qty=qty,
            price=price,
            was_price=was_price,
            selector_used=chosen_sel
        ))
    return items


async def paginate_and_scrape(play, cfg: SiteConfig, category_url: str, *, rate_delay: float = 1.5, debug: bool=False, visible: bool=False) -> List[ScrapedItem]:
    results: List[ScrapedItem] = []
    browser = await play.chromium.launch(headless=(not visible and not debug), args=['--no-sandbox'])
    ctx = await browser.new_context(
        locale='es-AR',
        timezone_id='America/Argentina/Buenos_Aires',
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
    )
    page = await ctx.new_page()
    try:
        url = category_url
        host = urlparse(category_url).netloc
        if not dns_resuelve(host):
            print(f"[error] DNS no resolvió {host}; omitiendo sitio {cfg.key}.")
            return results
        page_num = 1
        while True:
            if not await allowed_by_robots(url):
                print(f"[robots] Bloqueado: {url}")
                break
            try:
                await page.goto(url, wait_until='domcontentloaded', timeout=60000)
            except Exception as e:
                print(f"[error] goto {url} → {e}; omitiendo categoría/sitio {cfg.key}.")
                break

            await site_post_load(page, cfg)

            if cfg.wait_selector:
                try:
                    await page.wait_for_selector(cfg.wait_selector, timeout=15000)
                except Exception:
                    pass

            # Scroll progresivo para cargar tarjetas
            if cfg.js_scroll:
                for _ in range(8):
                    await page.mouse.wheel(0, 2400)
                    await page.wait_for_timeout(350)

            # Universo (VTEX) botón "Mostrar más"
            if cfg.key == 'universo':
                for _ in range(15):
                    try:
                        btn = await page.query_selector('button:has-text("Mostrar más"), a:has-text("Mostrar más")')
                        if not btn:
                            break
                        await btn.click()
                        await page.wait_for_timeout(900)
                    except Exception:
                        break

            cat_name = url.split('/')[-1] or 'categoria'

            # Debug: guardar HTML y screenshot
            if debug:
                try:
                    os.makedirs('debug', exist_ok=True)
                    safe = re.sub(r'[^a-zA-Z0-9_-]+','_', f"{cfg.key}_{cat_name}_{page_num}")
                    await page.screenshot(path=f"debug/{safe}.png", full_page=True)
                    html = await page.content()
                    with open(f"debug/{safe}.html", "w", encoding="utf-8") as f:
                        f.write(html)
                except Exception:
                    pass

            batch = await extract_items_from_page(page, cfg, category=cat_name, url=url)
            # Reintento para Mercurio si 0 items
            if cfg.key == 'mercurio' and not batch:
                # Esperar un poco más y re-scroll
                for _ in range(6):
                    await page.mouse.wheel(0, 2400)
                    await page.wait_for_timeout(400)
                batch = await extract_items_from_page(page, cfg, category=cat_name, url=url)
            results.extend(batch)

            # Paginación clásica si existiera
            next_url = None
            for sel in cfg.next_page_selectors:
                try:
                    nxt = await page.query_selector(sel)
                    if nxt:
                        href = await nxt.get_attribute('href')
                        if href:
                            next_url = urljoin(url, href)
                            break
                except Exception:
                    pass
            if not next_url or next_url == url:
                break
            url = next_url
            page_num += 1
            await page.wait_for_timeout(int(rate_delay * 1000))
    finally:
        await ctx.close()
        await browser.close()
    return results


def _round_pack_liters(x: Optional[float]) -> Optional[int]:
    # Maneja None, NaN y no-finitos
    if x is None:
        return None
    try:
        if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
            return None
    except Exception:
        return None
    try:
        packs = [1, 4, 10, 18, 20]
        best = min(packs, key=lambda p: abs(p - float(x)))
        if abs(best - float(x)) <= (0.6 if best in (1, 4, 10) else 2.0):
            return best
        return int(round(float(x)))
    except Exception:
        return None


def compute_comparatives(df: pd.DataFrame, pair_sites: Optional[Tuple[str,str]] = None) -> pd.DataFrame:
    """Calcula comparativos por KVI y (opcional) par de sitios.
    - Evita NaN/Inf en litros/price
    - Alinea dtypes para merge en 'kvi_key'
    """
    if df.empty:
        return df

    df = df.copy()
    # Normalizar numéricos y textos
    df['price'] = pd.to_numeric(df.get('price'), errors='coerce')
    df['was_price'] = pd.to_numeric(df.get('was_price'), errors='coerce')
    df['qty'] = pd.to_numeric(df.get('qty'), errors='coerce')
    df['brand'] = df.get('brand', '').fillna('').map(remove_accents_upper)
    df['unit'] = df.get('unit', '').astype(str)

    # Derivados comparables
    cond_l = df['unit'].str.upper().eq('L')
    df['litros'] = df['qty'].where(cond_l)
    df['litros_pack'] = df['litros'].apply(_round_pack_liters)
    df['hint'] = df['product_name'].map(extract_hint)
    df['kvi_key'] = df.apply(
        lambda r: f"{r['brand']}|{r['hint']}|{int(r['litros_pack'])}" if r['brand'] and pd.notna(r['litros_pack']) else None,
        axis=1
    )

    # ---------------- Min por grupo ----------------
    has_kvi = df.dropna(subset=['kvi_key']).copy()
    has_kvi_valid = has_kvi.dropna(subset=['price'])
    if not has_kvi_valid.empty:
        mins_idx = has_kvi_valid.groupby('kvi_key')['price'].idxmin()
        mins = has_kvi_valid.loc[mins_idx, ['kvi_key','site','price']].rename(columns={'site':'min_site','price':'min_price'})
        # Alinear tipos (evita error object vs int64)
        df['kvi_key'] = df['kvi_key'].astype('string')
        mins['kvi_key'] = mins['kvi_key'].astype('string')
        df = df.merge(mins, on='kvi_key', how='left')
        df['gap_vs_min'] = df['price'] - df['min_price']
        df['gap_vs_min_pct'] = df.apply(
            lambda r: (r['gap_vs_min']/r['min_price']) if pd.notna(r.get('min_price')) and r.get('min_price', 0) else None,
            axis=1
        )
        df['is_min'] = df['gap_vs_min'].fillna(0).eq(0).astype(int)
    else:
        df['min_site'] = df['min_price'] = df['gap_vs_min'] = df['gap_vs_min_pct'] = None
        df['is_min'] = 0

    # --------------- Comparación por par (A vs B) ---------------
    if pair_sites and all(pair_sites):
        A, B = pair_sites[0].lower(), pair_sites[1].lower()
        pivot = (df.dropna(subset=['kvi_key','price'])
                   .groupby(['kvi_key','site'], as_index=False)['price'].min())
        pa = pivot[pivot['site'].str.lower().eq(A)][['kvi_key','price']].rename(columns={'price':'pair_A_price'})
        pb = pivot[pivot['site'].str.lower().eq(B)][['kvi_key','price']].rename(columns={'price':'pair_B_price'})
        pair = pa.merge(pb, on='kvi_key', how='inner')
        pair['pair_diff_abs'] = pair['pair_A_price'] - pair['pair_B_price']
        pair['pair_diff_pct'] = pair.apply(lambda r: (r['pair_diff_abs']/r['pair_B_price']) if r['pair_B_price'] else None, axis=1)
        # Alinear tipos
        df['kvi_key'] = df['kvi_key'].astype('string')
        pair['kvi_key'] = pair['kvi_key'].astype('string')
        df = df.merge(pair.assign(pair_A=A, pair_B=B), on='kvi_key', how='left')
    else:
        df['pair_A'] = df['pair_B'] = df['pair_A_price'] = df['pair_B_price'] = df['pair_diff_abs'] = df['pair_diff_pct'] = None

    return df
    df = df.copy()
    # Normalizar numéricos y textos
    df['price'] = pd.to_numeric(df.get('price'), errors='coerce')
    df['was_price'] = pd.to_numeric(df.get('was_price'), errors='coerce')
    df['qty'] = pd.to_numeric(df.get('qty'), errors='coerce')
    df['brand'] = df.get('brand', '').fillna('').map(remove_accents_upper)
    df['unit'] = df.get('unit', '').astype(str)

    cond_l = df['unit'].str.upper().eq('L')
    df['litros'] = df['qty'].where(cond_l)
    df['litros_pack'] = df['litros'].apply(_round_pack_liters)
    df['hint'] = df['product_name'].map(extract_hint)
    df['kvi_key'] = df.apply(lambda r: f"{r['brand']}|{r['hint']}|{int(r['litros_pack'])}" if r['brand'] and pd.notna(r['litros_pack']) else None, axis=1)

    # Min por grupo
    has_kvi = df.dropna(subset=['kvi_key'])
    if not has_kvi.empty:
        g = has_kvi.groupby('kvi_key', as_index=False)
        mins = g.apply(lambda d: d.loc[d['price'].astype(float).idxmin()][['site','price']]).reset_index()
        mins.columns = ['kvi_key','_drop','min_site','min_price']
        mins = mins.drop(columns=['_drop'])
        df = df.merge(mins, on='kvi_key', how='left')
        df['gap_vs_min'] = df['price'] - df['min_price']
        df['gap_vs_min_pct'] = df.apply(lambda r: (r['gap_vs_min']/r['min_price']) if pd.notna(r.get('min_price')) and r.get('min_price', 0) else None, axis=1)
        df['is_min'] = df['gap_vs_min'].fillna(0).eq(0).astype(int)
    else:
        df['min_site'] = df['min_price'] = df['gap_vs_min'] = df['gap_vs_min_pct'] = None
        df['is_min'] = 0

    # Comparación por par (A vs B)
    if pair_sites and all(pair_sites):
        A, B = pair_sites[0].lower(), pair_sites[1].lower()
        pivot = (df.dropna(subset=['kvi_key'])
                   .groupby(['kvi_key','site'], as_index=False)['price'].min())
        pa = pivot[pivot['site'].str.lower().eq(A)][['kvi_key','price']].rename(columns={'price':'pair_A_price'})
        pb = pivot[pivot['site'].str.lower().eq(B)][['kvi_key','price']].rename(columns={'price':'pair_B_price'})
        pair = pa.merge(pb, on='kvi_key', how='inner')
        pair['pair_diff_abs'] = pair['pair_A_price'] - pair['pair_B_price']
        pair['pair_diff_pct'] = pair.apply(lambda r: (r['pair_diff_abs']/r['pair_B_price']) if r['pair_B_price'] else None, axis=1)
        pair['pair_A'] = A
        pair['pair_B'] = B
        df = df.merge(pair, on='kvi_key', how='left')
    else:
        df['pair_A'] = df['pair_B'] = df['pair_A_price'] = df['pair_B_price'] = df['pair_diff_abs'] = df['pair_diff_pct'] = None

    return df
    df = df.copy()
    df['brand'] = df['brand'].fillna('').map(remove_accents_upper)
    df['unit'] = df['unit'].astype(str)
    cond_l = df['unit'].str.upper().eq('L')
    df['litros'] = df['qty'].where(cond_l)
    df['litros_pack'] = df['litros'].map(_round_pack_liters)
    df['hint'] = df['product_name'].map(extract_hint)
    df['kvi_key'] = df.apply(lambda r: f"{r['brand']}|{r['hint']}|{int(r['litros_pack'])}" if r['brand'] and r['litros_pack'] else None, axis=1)

    # Min por grupo
    g = df.dropna(subset=['kvi_key']).groupby('kvi_key', as_index=False)
    mins = g.apply(lambda d: d.loc[d['price'].astype(float).idxmin()][['site','price']]).reset_index()
    mins.columns = ['kvi_key','_drop','min_site','min_price']
    mins = mins.drop(columns=['_drop'])
    df = df.merge(mins, on='kvi_key', how='left')
    df['gap_vs_min'] = df['price'] - df['min_price']
    df['gap_vs_min_pct'] = df['gap_vs_min'] / df['min_price']
    df['is_min'] = (df['gap_vs_min'].fillna(0) == 0).astype(int)

    # Comparación por par (A vs B)
    if pair_sites and all(pair_sites):
        A, B = pair_sites[0].lower(), pair_sites[1].lower()
        pivot = (df.dropna(subset=['kvi_key'])
                   .groupby(['kvi_key','site'], as_index=False)['price'].min())
        pa = pivot[pivot['site'].str.lower().eq(A)][['kvi_key','price']].rename(columns={'price':'pair_A_price'})
        pb = pivot[pivot['site'].str.lower().eq(B)][['kvi_key','price']].rename(columns={'price':'pair_B_price'})
        pair = pa.merge(pb, on='kvi_key', how='inner')
        pair['pair_diff_abs'] = pair['pair_A_price'] - pair['pair_B_price']
        pair['pair_diff_pct'] = pair['pair_diff_abs'] / pair['pair_B_price']
        pair['pair_A'] = A
        pair['pair_B'] = B
        df = df.merge(pair, on='kvi_key', how='left')
    else:
        df['pair_A'] = df['pair_B'] = df['pair_A_price'] = df['pair_B_price'] = df['pair_diff_abs'] = df['pair_diff_pct'] = None

    return df


async def run(sites: List[str], categorias: Optional[List[str]], out_csv: str,
              *, xlsx: bool=False, xlsx_path: Optional[str]=None,
              discover_all: bool=False, max_categories: int=30,
              debug: bool=False, visible: bool=False,
              pair_sites: Optional[Tuple[str,str]] = None) -> None:
    cfgs = [SITE_CONFIGS[s] for s in sites if s in SITE_CONFIGS]
    all_rows: List[ScrapedItem] = []
    async with async_playwright() as play:
        for cfg in cfgs:
            cats = list(cfg.category_urls)
            if discover_all:
                try:
                    cats = await discover_category_urls(play, cfg, max_categories=max_categories)
                    print(f"[discover] {cfg.key}: {len(cats)} categorías detectadas")
                except Exception as e:
                    print(f"[warn] Descubrimiento falló en {cfg.key}: {e}; uso categorías preconfiguradas")
            if categorias:
                cats = [u for u in cats if any(c.replace('_','-') in u for c in categorias)] or cats
            for cat_url in cats:
                print(f"Scrapeando {cfg.key} → {cat_url}")
                try:
                    rows = await paginate_and_scrape(play, cfg, cat_url, rate_delay=1.5, debug=debug, visible=visible)
                except Exception as e:
                    print(f"[error] {cfg.key} → {cat_url}: {e}")
                    rows = []
                all_rows.extend(rows)
                await asyncio.sleep(1.0)
    if not all_rows:
        print("[warn] No se encontraron productos; revise selectores/URLs.")

    df = pd.DataFrame([r.model_dump() for r in all_rows])
    if not df.empty:
        # Convertir a horario local (AR) y quitar timezone para Excel
        df['detected_at'] = pd.to_datetime(df['detected_at'], utc=True).dt.tz_convert('America/Argentina/Buenos_Aires').dt.tz_localize(None)

    # Comparativos
    df = compute_comparatives(df, pair_sites=pair_sites)

    # CSV
    df.to_csv(out_csv, index=False, quoting=csv.QUOTE_MINIMAL)
    print(f"OK → {out_csv} ({len(df)} filas)")

    # XLSX
    if xlsx:
        xlsx_out = xlsx_path or re.sub(r'(?i)\.csv$', '.xlsx', out_csv)
        try:
            with pd.ExcelWriter(xlsx_out, engine='openpyxl') as writer:
                sheet_name = 'precios_competencia'
                df.to_excel(writer, index=False, sheet_name=sheet_name)

                from openpyxl.utils import get_column_letter
                ws = writer.sheets[sheet_name]
                ws.freeze_panes = 'A2'
                ws.auto_filter.ref = ws.dimensions
                fmt_currency = '#,##0.00'
                fmt_number = '0.00'
                fmt_datetime = 'yyyy-mm-dd hh:mm'
                col_map = {c: i+1 for i, c in enumerate(df.columns)}
                for cname in ['price','was_price','min_price','gap_vs_min','pair_A_price','pair_B_price','pair_diff_abs']:
                    if cname in col_map:
                        col_letter = get_column_letter(col_map[cname])
                        for cell in ws[col_letter]:
                            cell.number_format = fmt_currency
                for cname in ['qty','litros','litros_pack','gap_vs_min_pct','pair_diff_pct']:
                    if cname in col_map:
                        col_letter = get_column_letter(col_map[cname])
                        for cell in ws[col_letter]:
                            cell.number_format = fmt_number
                if 'detected_at' in col_map:
                    col_letter = get_column_letter(col_map['detected_at'])
                    for cell in ws[col_letter]:
                        cell.number_format = fmt_datetime
                for i, col in enumerate(df.columns, start=1):
                    values = [str(col)] + df[col].astype(str).tolist()
                    max_len = max(len(v) for v in values if v is not None)
                    ws.column_dimensions[get_column_letter(i)].width = min(max(10, max_len*0.9), 60)

                # Resumen por sitio y 20L
                df_x = df.copy()
                resumen_site = (df_x.groupby('site')
                    .agg(productos=('product_name','count'),
                         precio_promedio=('price','mean'))
                    .reset_index())
                mask_20 = (df_x['litros_pack'] == 20)
                resumen_20 = (df_x[mask_20]
                    .groupby(['site','brand','hint'])
                    .agg(productos=('product_name','count'),
                         precio_promedio=('price','mean'))
                    .reset_index()
                    .sort_values(['site','brand','hint']))
                resumen_site.to_excel(writer, sheet_name='Resumen', index=False, startrow=1, startcol=0)
                resumen_20.to_excel(writer, sheet_name='Resumen', index=False, startrow=len(resumen_site)+4, startcol=0)

                # Comparativo del par (si aplica)
                if pair_sites and all(pair_sites):
                    A, B = pair_sites
                    comp_cols = ['kvi_key','brand','hint','litros_pack','pair_A_price','pair_B_price','pair_diff_abs','pair_diff_pct']
                    comp = df_x.dropna(subset=['pair_A_price','pair_B_price'])[comp_cols].drop_duplicates()
                    comp = comp.sort_values('pair_diff_abs')
                    comp.to_excel(writer, sheet_name=f'Comparativo_{A}_vs_{B}', index=False)

            print(f"OK → {xlsx_out}")
        except Exception as e:
            print(f"[warn] No se pudo exportar XLSX ({e}). Sugerencia: pip install openpyxl")


def parse_args(argv=None):
    import argparse
    p = argparse.ArgumentParser(description='Scraper de precios de competidores (pinturerías) — UNIFICADO')
    p.add_argument('--sites', nargs='+', default=['mercurio','atodocolor','santafepinturas','universo','rex','canada'],
                   help='Claves de sitios: mercurio | atodocolor | santafepinturas | universo | rex | canada | all')
    p.add_argument('--categorias', nargs='*', default=None,
                   help='Filtro por palabras en la URL de categorías (ej. latex-interior latex-exterior)')
    p.add_argument('--out', default=f"precios_competencia_{datetime.now().strftime('%Y%m%d')}.csv",
                   help='Archivo CSV de salida')
    p.add_argument('--xlsx', action='store_true', help='Exportar también a Excel (.xlsx)')
    p.add_argument('--xlsx-path', default=None, help='Ruta de salida para el XLSX (opcional)')
    p.add_argument('--all', action='store_true', help='Descubrir todas las categorías navegables del sitio (site-wide)')
    p.add_argument('--max-categories', type=int, default=30, help='Límite de categorías al usar --all')
    p.add_argument('--debug', action='store_true', help='Guardar screenshots y HTML en ./debug/')
    p.add_argument('--visible', action='store_true', help='Abrir navegador visible (headless OFF) para diagnóstico')
    p.add_argument('--pair-sites', nargs=2, metavar=('SITE_A','SITE_B'), default=None,
                   help='Comparar un par de sitios (ej.: rex canada) y agregar columnas pair_*')
    return p.parse_args(argv)


if __name__ == '__main__':
    args = parse_args()
    try:
        sites = list(args.sites)
        if any(str(s).lower() == 'all' for s in sites):
            sites = list(SITE_CONFIGS.keys())
        pair = tuple(args.pair_sites) if args.pair_sites else None
        asyncio.run(run(
            sites, args.categorias, args.out,
            xlsx=args.xlsx, xlsx_path=args.xlsx_path,
            discover_all=args.all, max_categories=args.max_categories,
            debug=args.debug, visible=args.visible,
            pair_sites=pair
        ))
    except KeyboardInterrupt:
        print('Abortado por usuario')
        sys.exit(130)
