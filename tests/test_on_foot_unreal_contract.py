"""Offline contract checks for the on-foot Unreal prototype.

These are source/config checks only; native UE 5.8 runtime evidence is
separately required before advertising a feature as tested
(tools/verify_on_foot_candidate.py, -LabOnFootSmokeTest).

The checks are deliberately layout-independent: ALabVehicle is split across
LabVehicle.cpp, LabVehicleOnFoot.cpp and LabInputCheck.cpp, and whitespace is
ignored, so a refactor that keeps the safety contract keeps these tests green.
"""
from pathlib import Path
import re
import unittest

ROOT=Path(__file__).resolve().parents[1]
CODE=ROOT/"Unreal/Source/SoffumbergoLab"


def _squash(text):
    return re.sub(r"\s+","",text)


def source(*names):
    """Whitespace-free concatenation of the named files (all module files if none)."""
    paths=[CODE/name for name in names] if names else sorted(CODE.glob("*.[ch]*"))
    return _squash("\n".join(path.read_text(encoding="utf-8") for path in paths))


VEHICLE=("LabVehicle.h","LabVehicle.cpp","LabVehicleOnFoot.cpp","LabInputCheck.cpp")


class SourceContract(unittest.TestCase):
    def assertHas(self,needle,haystack):
        self.assertIn(_squash(needle),haystack)

    def assertHasNot(self,needle,haystack):
        self.assertNotIn(_squash(needle),haystack)


class FootMouseContractTests(SourceContract):
    def test_input_mappings_are_present_and_not_duplicated(self):
        text=(ROOT/"Unreal/Config/DefaultInput.ini").read_text(encoding="utf-8")
        actions=re.findall(r'^\+ActionMappings=\(ActionName="(.*?)".*?Key=([^\)]+)\)',text,re.M)
        self.assertEqual([key for action,key in actions if action=="Interact"],["E"])
        axes=re.findall(r'^\+AxisMappings=\(AxisName="([^"]+)".*?Key=([^\)]+)\)',text,re.M)
        for axis,keys in {"WalkForward":{"W","S","Up","Down"},
                          "WalkRight":{"A","D","Left","Right"},
                          "MouseLookYaw":{"MouseX"},
                          "MouseLookPitch":{"MouseY"}}.items():
            self.assertEqual({k for a,k in axes if a==axis},keys)
            self.assertEqual(len([k for a,k in axes if a==axis]),len(keys))

    def test_reentry_uses_persistent_vehicle_link_not_pawn_owner(self):
        mouse=source("SoffumbergoFootMouse.h")
        car=source(*VEHICLE)
        self.assertHas("ParkedVehicle.Get()==InVehicle",mouse)
        self.assertHas("Explorer->IsAssociatedWith(this)",car)
        self.assertHasNot("Explorer->GetOwner()!=this",car)
        self.assertHas("PC->Possess(this)",car)
        self.assertHas("PC->Possess(Explorer)",car)

    def test_physics_and_diagnostic_isolation_contract(self):
        car=source(*VEHICLE)
        self.assertHas("bInputCheck||CircuitPilot||InputKeys.Num()||BenchmarkSeconds>0",car)
        self.assertHas("OverlapBlockingTestByChannel",car)
        self.assertHas("ImpactNormal.Z<0.72f",car)
        self.assertHas("M->SetBrakeTorque(5000,Wheel)",car)
        self.assertHas("LabOnFootSmokeTest",car)
        self.assertHas("walking_on_ground",car)
        self.assertHas("parked_vehicle_displacement_cm",car)

    def test_companion_is_real_follower_without_teleporting(self):
        follower=source("SoffumbergoCompanionMouse.cpp")
        header=source("SoffumbergoCompanionMouse.h")
        car=source(*VEHICLE)
        self.assertHas("bRunPhysicsWithNoController=true",follower)
        self.assertHas("bianca.bianca",follower)
        self.assertHas("GetCharacterMovement()->AddInputVector(To/Dist,true)",follower)
        self.assertHas("if(Dist>65.f)",follower)
        self.assertHasNot("Dist<500.f",follower)
        self.assertHas("InitCapsuleSize(5.f,11.f)",follower)
        self.assertHas("SoffumbergoFitMouseMesh(GetMesh(),Asset,18.0,11.f,VisualBounds)",follower)
        self.assertHasNot("SetActorLocation(",follower)
        self.assertHasNot("TeleportTo(",follower)
        self.assertHas("HasLeader",header)
        self.assertHas("WalkingCompanion=Companion;",car)
        self.assertHas("Companion->Follow(Explorer);",car)
        self.assertHas("bFootSmokeCompanionGrounded",car)
        self.assertHas("companion_near_parked_car",car)
        self.assertHas("Friend->Destroy()",car)
        self.assertHas("no safe ground for companion Bombi",car)

    def test_no_second_orphan_mouse_if_possession_fails(self):
        car=source(*VEHICLE)
        self.assertRegex(car,r"if\(PC->GetPawn\(\)!=Explorer\).{0,500}Friend->Destroy\(\)")
        self.assertHas("WalkingCompanion.Reset()",car)
        self.assertHas("bFootSmokeCompanionSpawned&&bFootSmokeCompanionMoved",car)

    def test_mouse_proportions_and_character_movement(self):
        mouse=source("SoffumbergoFootMouse.cpp")
        self.assertHas("InitCapsuleSize(5.f,11.f)",mouse)
        self.assertHas("MaxWalkSpeed=85.f",mouse)
        self.assertHas("/Game/Imported/bernie.bernie",mouse)
        self.assertHas("SoffumbergoFitMouseMesh(GetMesh(),Existing,18.0,11.f,VisualBounds)",mouse)
        self.assertHasNot("SetActorLocation(",mouse)
        self.assertHasNot("TeleportTo(",mouse)

    def test_shared_mouse_fit_uses_real_bounds_and_uniform_scale(self):
        fit=source("SoffumbergoMouseFit.h")
        self.assertHas("OutBounds=Asset->GetBounds()",fit)
        self.assertHas("OutBounds.BoxExtent.Z",fit)
        self.assertHas("Mesh->SetRelativeScale3D(FVector(Scale))",fit)
        self.assertHas("FVector(-OutBounds.Origin.X*Scale,-OutBounds.Origin.Y*Scale",fit)

    def test_no_mouse_or_companion_teleport_anywhere_in_module(self):
        everything=source()
        for forbidden in ("Explorer->SetActorLocation(","Companion->SetActorLocation(",
                          "Friend->SetActorLocation(","Explorer->TeleportTo(","Companion->TeleportTo("):
            self.assertHasNot(forbidden,everything)


if __name__=="__main__":
    unittest.main()
