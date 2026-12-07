# tidetable quick start

```python
import tidetable

rec = tidetable.read("levels.txt")
hourly = rec.resample("1h")
print(hourly.max_level())
```

Written for version 0.4.
