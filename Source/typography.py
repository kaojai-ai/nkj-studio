"""Shared display typography. Keep the title consistent with Studio."""
from pathlib import Path
from PIL import ImageFont
from io import BytesIO

TITLE = "N'KaoJai"
OUTFIT = Path(__file__).resolve().parents[1] / "Materials" / "Outfit.ttf"

def outfit(size, weight=700):
    font=ImageFont.truetype(str(OUTFIT),size)
    font.set_variation_by_axes([weight])
    return font

def title_face(weight=700):
    """Freeze a single axis position for print engines without variable support."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    instance = instantiateVariableFont(TTFont(str(OUTFIT)),{'wght':weight},updateFontNames=True)
    result=BytesIO()
    instance.save(result)
    result.seek(0)
    return result
