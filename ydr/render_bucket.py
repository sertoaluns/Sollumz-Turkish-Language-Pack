from szio.gta5 import RenderBucket, RenderMask


RenderBucketEnumItems = tuple((enum.name, f"{label} ({enum.value})", desc, enum.value) for enum, label, desc in (
    (RenderBucket.OPAQUE, "Opaque", "Opak nesne, alfasız"),
    (RenderBucket.ALPHA, "Alpha", "Gölgesiz alfa, genellikle camda kullanılır"),
    (RenderBucket.DECAL, "Decal", "Alfalı çıkartma, gölgesiz"),
    (RenderBucket.CUTOUT, "Cutout", "Alfalı ve gölgeli kesik (cutout), çitlerde kullanılır"),
    (RenderBucket.NO_SPLASH, "No Splash", "Yalnızca 'vehicle_nosplash' shader'ı ile kullanılır"),
    (RenderBucket.NO_WATER, "No Water", "Yalnızca 'vehicle_nowater' shader'ı ile kullanılır"),
    (RenderBucket.WATER, "Water", "Su shader'ları"),
    (RenderBucket.DISPLACEMENT_ALPHA, "Displacement Alpha",
     "Sahnedeki tüm nesnelere deplasman efekti uygulamak için en son çizilir. Yalnızca 'glass_displacement' shader'ı ile kullanılır"),
))


RenderMaskEnumFlagItems = tuple((enum.name, label, desc, enum.value) for enum, label, desc in (
    (RenderMask.DEFAULT, "Default", "Rendered in the main view"),
    (RenderMask.SHADOW, "Shadow", "Casts shadows"),
    (RenderMask.REFLECTION, "Reflection", "Rendered in reflections"),
    (RenderMask.MIRROR, "Mirror", "Rendered in mirrors"),
    (RenderMask.WATER, "Water", "Rendered in water reflections"),
))
