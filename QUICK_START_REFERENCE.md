# Quick Reference Card - Auto-Optimizer

## 🚀 Command
```powershell
python simplified_cli.py
```

## 📋 Input Steps

```
1. Number of pickup hotels: [type number]
2. Passengers for each hotel: [type count, repeat for each]
3. Number of feeders: [type number]
4. Number of coaches: [type number]
5. Region: [type name or number]
6. Destination: [type name or number]
7. Confirm: [type 'yes']
```

## 🗺️ Regions (10 Available)

1. Changi (3 hotels)
2. East Coast (2 hotels)
3. North (3 hotels)
4. CBD (3 hotels)
5. West (2 hotels)
6. North-West (2 hotels)
7. Orchard (2 hotels)
8. Sentosa (1 hotel)
9. Kallang (1 hotel)
10. Geylang (1 hotel)

## 📍 Destinations (8 Available)

1. Marina Bay Sands
2. Sentosa Island
3. Changi Airport
4. Gardens by the Bay
5. Universal Studios Singapore
6. Singapore Zoo
7. Bukit Timah Nature Reserve
8. Jurong Bird Park

## 📊 Output Includes

✓ Selected hotels
✓ Final pickup location
✓ Feeder van routes (distance, time)
✓ Coach routes (passenger load)
✓ Fuel cost
✓ Maintenance cost
✓ Total cost
✓ Cost per passenger

## 💾 Constraints

- Feeder capacity: 13 pax per van
- Coach capacity: 45 pax per bus
- Feeder efficiency: 12 km/liter
- Coach efficiency: 4 km/liter
- Fuel price: SGD 1.80/liter

## 📈 Example

```
Input:
  Hotels: 3
  Passengers: 35, 25, 15 (= 75 total)
  Feeders: 5
  Coaches: 2
  Region: Changi
  Destination: Marina Bay Sands

Output:
  ✓ Hotels: Changi Airport, Crowne Plaza, Aerotel
  ✓ Feeders: 4 vans, 15.26 km
  ✓ Coaches: 2 buses, 37.18 km
  ✓ COST: SGD 30.60 (SGD 0.41/pax)
```

## 🧪 Testing

```powershell
# Single scenario test
python test_simplified.py

# Multi-region test
python test_multi_region.py

# Static demo
python test_optimizer.py
```

## 📚 Documentation

- **AUTO_OPTIMIZER_GUIDE.md** - Complete guide
- **SYSTEM_FULLY_AUTOMATED.md** - What was delivered
- **README.md** - Updated overview
- **This file** - Quick reference

## ✅ Status

✓ Works for all Singapore regions
✓ All tests passing
✓ Complete terminal output
✓ Cost calculation verified
✓ Ready to use

## 🎯 Try It Now

```powershell
python simplified_cli.py
```

Answer 6 simple questions → Get optimized routes instantly! 🚀
