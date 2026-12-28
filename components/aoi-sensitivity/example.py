from gazekit.aoi_sensitivity import compare, eye_sizes

regions = eye_sizes()
rows = [
    dict(
        aoi_label=r.name,
        count=i,
        duration_ms=i * 100,
        mean_ms=100,
        threshold=0.5,
        face_duration_ratio=i / 4,
    )
    for i, r in enumerate(regions, 1)
]
changes = compare(rows, regions)
assert changes[1]["added_count"] == 1
print(changes[1])
