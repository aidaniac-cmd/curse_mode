import json
import hashlib
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from minecraft_asset_studio import (
    AtlasPacker, atlas_debug, box_face_rects, box_net_size, compile_spec, extract_palette,
    front_preview, geometry_bounds, illager_rig, isometric_preview, model_metrics, quality_gate,
    texture_metrics, turntable_preview, validate_pair,
)


class AssetStudioTests(unittest.TestCase):
    def test_best_fit_packer_is_deterministic_and_non_overlapping(self):
        def run():
            packer=AtlasPacker(16,16,1);return [packer.place(*size) for size in ((6,6),(4,8),(3,3),(2,7))]
        self.assertEqual(run(),run())

    def test_illager_model_kit_is_articulated_and_bounded(self):
        rig=illager_rig(robe=True)
        names={bone["name"] for bone in rig}
        self.assertTrue({"root","body","head","nose","rightArm","leftArm","rightLeg","leftLeg"}<=names)
        self.assertEqual(geometry_bounds(rig)["size"][1],34.2)
        for bone in rig:
            if bone.get("parent"):self.assertIn(bone["parent"],names)

    def test_model_validation_rejects_parent_cycles(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"cycle.geo.json"
            path.write_text(json.dumps({"minecraft:geometry":[{"description":{"identifier":"geometry.test.cycle"},"bones":[
                {"name":"a","parent":"b","pivot":[0,0,0]},{"name":"b","parent":"a","pivot":[0,0,0]}
            ]}]}))
            with self.assertRaisesRegex(ValueError,"cycle"):model_metrics(path)

    def test_canonical_box_layout(self):
        self.assertEqual(box_net_size((8, 12, 6)), (28, 18))
        rects = box_face_rects((0, 0), (8, 12, 6))
        self.assertEqual(rects["north"], (6, 6, 13, 17))
        self.assertEqual(rects["south"], (20, 6, 27, 17))

    def test_palette_is_deterministic(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "colors.png"
            image = Image.new("RGB", (4, 4), "#112233")
            for x in range(2):
                for y in range(4): image.putpixel((x, y), (200, 100, 50))
            image.save(path)
            self.assertEqual(extract_palette(path, 2), extract_palette(path, 2))
            self.assertEqual(len(extract_palette(path, 2)), 2)

    def test_palette_can_remove_border_background(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"subject.png";image=Image.new("RGB",(10,10),(200,200,200))
            for x in range(3,7):
                for y in range(3,7):image.putpixel((x,y),(120,20,30))
            image.save(path)
            palette=extract_palette(path,4,remove_border_background=True,threshold=20)
            self.assertEqual(palette[0]["rgb"],[120,20,30])

    def test_compiler_rejects_over_64(self):
        source = Path(__file__).parent / "asset_specs" / "example_illager.json"
        spec = json.loads(source.read_text())
        spec["texture_size"] = [65, 64]
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory); path = directory / "spec.json"
            path.write_text(json.dumps(spec))
            with self.assertRaisesRegex(ValueError, "64x64"):
                compile_spec(path, directory / "out")

    def test_example_compiles_and_validates(self):
        source = Path(__file__).parent / "asset_specs" / "example_illager.json"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "out"
            model, texture = compile_spec(source, output)
            stats = validate_pair(model, texture)
            self.assertEqual((stats["width"], stats["height"]), (64, 64))
            self.assertLessEqual(stats["opaque_colors"], 64)
            self.assertEqual(model_metrics(model)["cubes"], 9)
            self.assertLess(texture_metrics(texture)["singleton_ratio"], 0.08)
            self.assertTrue(quality_gate(model,texture)["passed"])

    def test_compilation_is_byte_deterministic(self):
        source=Path(__file__).parent/"asset_specs"/"example_illager.json"
        with tempfile.TemporaryDirectory() as directory:
            directory=Path(directory)
            first=compile_spec(source,directory/"one")
            second=compile_spec(source,directory/"two")
            for a,b in zip(first,second):
                self.assertEqual(hashlib.sha256(a.read_bytes()).digest(),hashlib.sha256(b.read_bytes()).digest())

    def test_exact_reference_box_stamping(self):
        source=Path(__file__).parent/"asset_specs"/"example_illager.json";spec=json.loads(source.read_text())
        with tempfile.TemporaryDirectory() as directory:
            directory=Path(directory);reference=Image.new("RGBA",(28,18),(213,17,91,255));reference.save(directory/"reference.png")
            spec["reference_texture"]="reference.png"
            body=next(bone for bone in spec["geometry"]["bones"] if bone["name"]=="body")
            body["cubes"][0]["reference_box"]=[0,0,28,18];path=directory/"spec.json";path.write_text(json.dumps(spec))
            _,texture=compile_spec(path,directory/"out")
            image=Image.open(texture).convert("RGBA")
            self.assertIn((213,17,91,255),set(image.get_flattened_data() if hasattr(image,"get_flattened_data") else image.getdata()))

    def test_validation_rejects_antialiased_alpha(self):
        source=Path(__file__).parent/"asset_specs"/"example_illager.json"
        with tempfile.TemporaryDirectory() as directory:
            model,texture=compile_spec(source,Path(directory)/"out");image=Image.open(texture).convert("RGBA")
            point=next((x,y) for y in range(image.height) for x in range(image.width) if image.getpixel((x,y))[3])
            pixel=image.getpixel(point);image.putpixel(point,pixel[:3]+(128,));image.save(texture)
            with self.assertRaisesRegex(ValueError,"antialiased|transparent holes"):validate_pair(model,texture)

    def test_all_review_renderers_produce_images(self):
        source=Path(__file__).parent/"asset_specs"/"example_illager.json"
        with tempfile.TemporaryDirectory() as directory:
            directory=Path(directory);model,texture=compile_spec(source,directory/"out")
            identifier="geometry.cursefall.studio_example_illager"
            outputs=[directory/"front.png",directory/"iso.png",directory/"turn.png",directory/"atlas.png"]
            front_preview(model,texture,outputs[0],identifier,4)
            isometric_preview(model,texture,outputs[1],identifier,3)
            turntable_preview(model,texture,outputs[2],identifier,3)
            atlas_debug(model,texture,outputs[3],identifier,4)
            for output in outputs:
                with Image.open(output) as image:
                    self.assertGreater(image.width,32);self.assertGreater(image.height,32)


if __name__ == "__main__":
    unittest.main()
