from szio.gta5 import LightFlashiness

LightFlashinessEnumItems = tuple((enum.name, f"{label} ({enum.value})", desc, enum.value) for enum, label, desc in (
    (LightFlashiness.CONSTANT, "Constant", "Yanıp sönmeden sabit aydınlatma"),
    (LightFlashiness.RANDOM, "Random", "Işık rastgele yanıp söner"),
    (LightFlashiness.RANDOM_OVERRIDE_IF_WET, "Random Override If Wet", "Işık ıslaksa rastgele yanıp söner"),
    (LightFlashiness.ONCE_PER_SECOND, "Once Per Second", "Saniyede bir kez yanıp söner"),
    (LightFlashiness.TWICE_PER_SECOND, "Twice Per Second", "Saniyede iki kez yanıp söner"),
    (LightFlashiness.FIVE_PER_SECOND, "Five Per Second", "Saniyede beş kez yanıp söner"),
    (LightFlashiness.RANDOM_FLASHINESS, "Random Flashiness", "Rastgele Yanıp Söner"),
    (LightFlashiness.OFF, "Off", "Işığı Kapatır"),
    (LightFlashiness.UNUSED, "Unused", "Kullanılmıyor"),
    (LightFlashiness.ALARM, "Alarm", "Alarm sireni gibi yanıp söner"),
    (LightFlashiness.ON_WHEN_RAINING, "On When Raining", "Yalnızca yağmur yağarken yanıp söner"),
    (LightFlashiness.CYCLE_1, "Cycle 1", "Döngü 1"),
    (LightFlashiness.CYCLE_2, "Cycle 2", "Döngü 2"),
    (LightFlashiness.CYCLE_3, "Cycle 3", "Döngü 3"),
    (LightFlashiness.DISCO, "Disco", "Disko ışığı gibi yanıp söner"),
    (LightFlashiness.CANDLE, "Candle", "Mum alevi gibi titreşir"),
    (LightFlashiness.PLANE, "Plane", "Uçak iniş pisti gibi yanıp söner(?)"),
    (LightFlashiness.FIRE, "Fire", "Alev gibi titreşir"),
    (LightFlashiness.THRESHOLD, "Threshold", "Eşik"),
    (LightFlashiness.ELECTRIC, "Electric", "Elektrik"),
    (LightFlashiness.STROBE, "Strobe", "Flaşör ışığı gibi yanıp söner")
))
