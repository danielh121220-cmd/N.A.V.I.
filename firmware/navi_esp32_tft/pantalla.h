#pragma once
#include <LovyanGFX.hpp>
#include "config.h"
#include "fuentes.h"

class PantallaNavi : public lgfx::LGFX_Device {
  lgfx::Panel_ST7789 panel;
  lgfx::Bus_SPI bus;
  lgfx::Light_PWM luz;

public:
  PantallaNavi() {
    {
      auto c = bus.config();
      c.spi_host = SPI3_HOST;
      c.spi_mode = 0;
      c.freq_write = TFT_SPI_HZ;
      c.freq_read = 16000000;
      c.spi_3wire = true;
      c.use_lock = true;
      c.dma_channel = SPI_DMA_CH_AUTO;
      c.pin_sclk = PIN_TFT_SCK;
      c.pin_mosi = PIN_TFT_MOSI;
      c.pin_miso = -1;
      c.pin_dc = PIN_TFT_DC;
      bus.config(c);
      panel.setBus(&bus);
    }
    {
      auto c = panel.config();
      c.pin_cs = PIN_TFT_CS;
      c.pin_rst = PIN_TFT_RST;
      c.pin_busy = -1;
      c.panel_width = 240;
      c.panel_height = 320;
      c.offset_x = 0;
      c.offset_y = 0;
      c.offset_rotation = 0;
      c.readable = false;
      c.invert = TFT_INVERTIR;
      c.rgb_order = false;
      c.dlen_16bit = false;
      c.bus_shared = false;
      panel.config(c);
    }
    {
      auto c = luz.config();
      c.pin_bl = PIN_TFT_BL;
      c.invert = false;
      c.freq = 20000;
      c.pwm_channel = 7;
      luz.config(c);
      panel.setLight(&luz);
    }
    setPanel(&panel);
  }
};

PantallaNavi tft;
LGFX_Sprite franja0(&tft), franja1(&tft);
LGFX_Sprite *franjas[2] = { &franja0, &franja1 };
lgfx::PointerWrapper datos17, datos22, datos30;
lgfx::VLWfont letra17, letra22, letra30;
bool lienzoOk = false;

bool pantallaIniciar() {
  tft.init();
  tft.setRotation(TFT_ROTACION);
  tft.setBrightness(0);
  tft.fillScreen(TFT_WHITE);
  lienzoOk = true;
  for (int i = 0; i < 2; i++) {
    franjas[i]->setPsram(false);
    franjas[i]->setColorDepth(16);
    lienzoOk = lienzoOk && franjas[i]->createSprite(240, TFT_FRANJA) != nullptr;
  }
  datos17.set(fuente17, fuente17_len);
  datos22.set(fuente22, fuente22_len);
  datos30.set(fuente30, fuente30_len);
  letra17.loadFont(&datos17);
  letra22.loadFont(&datos22);
  letra30.loadFont(&datos30);
  return lienzoOk;
}
