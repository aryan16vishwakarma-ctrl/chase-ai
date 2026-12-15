from enum import IntFlag

import comtypes.gen._00020430_0000_0000_C000_000000000046_0_2_0 as __wrapper_module__
from comtypes.gen._00020430_0000_0000_C000_000000000046_0_2_0 import (
    OLE_XPOS_PIXELS, IUnknown, OLE_XSIZE_PIXELS, IPictureDisp,
    DISPMETHOD, OLE_XSIZE_CONTAINER, VgaColor, Monochrome,
    OLE_YSIZE_CONTAINER, Library, DISPPROPERTY, OLE_YSIZE_HIMETRIC,
    FONTBOLD, COMMETHOD, Unchecked, GUID, IFontEventsDisp, StdFont,
    typelib_path, OLE_YPOS_HIMETRIC, Checked, dispid,
    OLE_XSIZE_HIMETRIC, IPicture, _lcid, DISPPARAMS, BSTR, IFont,
    Gray, FONTUNDERSCORE, OLE_HANDLE, StdPicture, Default, FONTITALIC,
    OLE_XPOS_CONTAINER, IDispatch, Font, Color, OLE_YSIZE_PIXELS,
    CoClass, FONTSTRIKETHROUGH, IEnumVARIANT, _check_version,
    OLE_ENABLEDEFAULTBOOL, OLE_COLOR, FONTNAME, Picture, HRESULT,
    OLE_CANCELBOOL, FONTSIZE, OLE_XPOS_HIMETRIC, FontEvents,
    OLE_YPOS_PIXELS, VARIANT_BOOL, IFontDisp, OLE_OPTEXCLUSIVE,
    EXCEPINFO, OLE_YPOS_CONTAINER
)


class LoadPictureConstants(IntFlag):
    Default = 0
    Monochrome = 1
    VgaColor = 2
    Color = 4


class OLE_TRISTATE(IntFlag):
    Unchecked = 0
    Checked = 1
    Gray = 2


__all__ = [
    'OLE_XPOS_PIXELS', 'Gray', 'OLE_TRISTATE', 'FONTUNDERSCORE',
    'OLE_HANDLE', 'OLE_XSIZE_PIXELS', 'IPictureDisp', 'Default',
    'StdPicture', 'FONTITALIC', 'OLE_XPOS_CONTAINER',
    'OLE_XSIZE_CONTAINER', 'Font', 'VgaColor', 'Color',
    'OLE_YSIZE_PIXELS', 'Monochrome', 'LoadPictureConstants',
    'OLE_YSIZE_CONTAINER', 'FONTSTRIKETHROUGH', 'Library',
    'OLE_YSIZE_HIMETRIC', 'FONTBOLD', 'OLE_ENABLEDEFAULTBOOL',
    'Unchecked', 'OLE_COLOR', 'FONTNAME', 'IFontEventsDisp',
    'Picture', 'StdFont', 'OLE_CANCELBOOL', 'typelib_path',
    'FONTSIZE', 'OLE_XPOS_HIMETRIC', 'OLE_YPOS_HIMETRIC',
    'FontEvents', 'Checked', 'OLE_YPOS_PIXELS', 'IFontDisp',
    'OLE_XSIZE_HIMETRIC', 'IPicture', 'OLE_OPTEXCLUSIVE', 'IFont',
    'OLE_YPOS_CONTAINER'
]

