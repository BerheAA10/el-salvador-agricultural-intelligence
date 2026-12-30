"""Standard-library checks of the public data and Python portfolio calculations."""
import math
import unittest
from portfolio_data import (
    CULTIVARS, CROPS, WATER_METRICS, WITHHELD, data, figures,
    annual_rows, grid_rows, reg_rows, regression_stats, selected_stats,
    crop_rows, filter_figures, figure_html, figure_path, boundary, boundary_rows,
)
class PublicDataTests(unittest.TestCase):
    def test_design(self):
        d=data()
        self.assertEqual(len(d["annual"]),620)
        self.assertEqual(len(d["grid"]),4940)
        self.assertNotIn("landCover",d)
        self.assertEqual(len(annual_rows("Expected_yield_t_ha","C2",150,2010,2020)),11)
        self.assertEqual(len(grid_rows("Grain_WP_kg_m3","C3",225)),247)
    def test_all_regressions_match(self):
        self.assertEqual(len(data()["stats"]),88)
        for source in data()["stats"]:
            with self.subTest(period=source["period"],variable=source["variable"],cultivar=source["cultivar"]):
                computed=regression_stats(reg_rows(source["period"],source["variable"],source["cultivar"]))
                self.assertEqual(computed["n"],source["n"])
                for field in ("R2","RMSE_mm","MAE_mm","Bias_mm","slope","intercept"):
                    if source[field] is None:
                        self.assertIsNone(computed[field])
                    else:
                        self.assertAlmostEqual(computed[field],source[field],places=7)
    def test_individual_year(self):
        rows=reg_rows("Growing_season","ET","C2",2025)
        self.assertTrue(all(r["Year"]==2025 and r["Cultivar"]=="C2" for r in rows))
        self.assertEqual(len(rows),227)
        self.assertAlmostEqual(selected_stats("Growing_season","ET","C2",2025)["RMSE_mm"],70.01706564001776)
    def test_restricted_crop_records(self):
        self.assertEqual(len(data()["cropAccounting"]),30)
        for method in ("Source_area","Capacity_capped"):
            for system in ("TA","TR","TI"):
                a=crop_rows(method,system)
                self.assertEqual({r["Crop"] for r in a},set(CROPS))
                self.assertEqual(len(a),5)
                for r in a:
                    self.assertEqual(set(r),{"Method","System","Crop","Crop_name",*WATER_METRICS})
                    self.assertAlmostEqual(r["ETa_Mm3"],r["T_Mm3"]+r["E_Mm3"],delta=1e-6)
        self.assertAlmostEqual(sum(r["ETa_Mm3"] for r in crop_rows("Source_area","TA")),7665.787041890597)
    def test_gallery_restrictions(self):
        fs=figures()
        self.assertEqual(len(fs),70)
        self.assertTrue(all(figure_path(f).is_file() for f in fs))
        self.assertFalse(WITHHELD & {f["file"] for f in fs})
        self.assertEqual(len(filter_figures("regression")),2)
        self.assertFalse(any(f["file"].startswith("v3_qa_") for f in fs))
        self.assertEqual(len(filter_figures(query="impossible query 12345")),0)
        self.assertTrue(all(f["category"]=="land" for f in filter_figures("land")))
    def test_national_boundary(self):
        b=boundary()
        self.assertEqual(b["crs"],"EPSG:4326")
        self.assertEqual(len(b["rings"]),22)
        self.assertEqual(len(boundary_rows()),24158)
        for ring in b["rings"]:
            self.assertEqual(ring[0],ring[-1])
            self.assertTrue(all(-90.2<x<-87.5 and 13.05<y<14.55 for x,y in ring))
    def test_water_figure_headings(self):
        f=next(f for f in figures() if f["file"]=="cross_product_maps.png")
        self.assertEqual(f["title"],"Associated water-use maps: DSSAT")
        self.assertEqual(f["category"],"water")
        self.assertEqual(len(f["headingOverlays"]),4)
        self.assertEqual(len(f["overlays"]),16)
        self.assertNotIn("WaPOR",f["title"])
        markup=figure_html(f)
        for o in f["headingOverlays"]:
            self.assertIn(">"+o["label"]+"</span>",markup)
    def test_non_destructive_overlay_markup(self):
        f=next(f for f in figures() if f["overlays"])
        html=figure_html(f)
        self.assertIn("data:image/",html)
        self.assertIn("container-type:inline-size",html)
        for overlay in f["overlays"]:
            self.assertIn(">"+overlay["label"]+"</span>",html)
        self.assertNotIn("GF0001",html)
if __name__=="__main__":
    unittest.main()
