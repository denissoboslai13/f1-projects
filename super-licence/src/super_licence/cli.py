import sys
from pathlib import Path
from super_licence.load import load_drivers, load_standings, load_seasons, load_scales
from super_licence.validate import validate_all
from super_licence.engine import all_season_points, qualifying_points

DATA = Path(__file__).parents[2] / "data"

def main() -> None:
    year = int(sys.argv[1])
    driver = sys.argv[2] if len(sys.argv) > 2 else None
    drivers, i1 = load_drivers(DATA / "drivers.csv")
    standings, i2 = load_standings(DATA / "standings.csv")
    seasons, i3 = load_seasons(DATA / "seasons.csv")
    scales, i4 = load_scales(DATA / "scales.csv")
    
    issues = i1 + i2 + i3 + i4 + validate_all(drivers, standings, seasons, scales)
    errors = [i for i in issues if i.severity == "error"]
    if errors:
        for e in errors:
            print(f"{e.file}:{e.line}: {e.message}")
        sys.exit(1)

    points = all_season_points(standings, seasons, scales)
    results = [qualifying_points(d.driver_id, year, points) for d in drivers]
    sorted_results = sorted(results, key=lambda q: q.total, reverse=True)
    names = {d.driver_id: d.display_name for d in drivers}
    ranked = [q for q in sorted_results if q.total > 0]

    if driver:
        if driver not in names:
            print(f"{driver} not in data")
            sys.exit(1)
        q = qualifying_points(driver, year, points)
        print(f"\n{names[driver]} ({driver})")
        print(q.explain())  # TODO
    else:
        print(f"Super Licence points, application year {year} (UNOFFICIAL)\n")
        print(f"{'#':>3}  {'Driver':<25}{'Points':>7}  {'Window':<11}{'40+':<3}")
        print("-" * 48)
        for rank, q in enumerate(ranked, start=1):
            window_years = f"{q.window_i[0].year}-{q.window_i[-1].year}" if q.used == "i" else f"{q.window_ii[0].year}-{q.window_ii[-1].year}"
            flag = "yes" if q.total >= 40 else "no"
            print(f"{rank:>3}  {names[q.driver_id]:<25}{q.total:>7}  {window_years:<11}{flag}")

    print("\nUnofficial, not FIA-issued. Bonuses (penalty-free, FP, World Cup) excluded.")
    print("40 points alone does not make a driver eligible.")

if __name__ == "__main__":
    main()