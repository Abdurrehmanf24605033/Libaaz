def store_map(request):
    """Provide store location for Google Map in footer. Set map_lat, map_lng in Dashboard → Settings → Store."""
    try:
        from .models import Setting
        qs = Setting.objects.filter(key__in=('map_lat', 'map_lng')).values('key', 'value')
        vals = {r['key']: r['value'] for r in qs}
        return {
            'store_map_lat': vals.get('map_lat') or '48.8584',
            'store_map_lng': vals.get('map_lng') or '2.2945',
        }
    except Exception:
        return {'store_map_lat': '48.8584', 'store_map_lng': '2.2945'}
