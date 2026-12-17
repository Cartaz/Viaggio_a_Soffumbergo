using UnrealBuildTool;
using System.Collections.Generic;
public class SoffumbergoLabEditorTarget : TargetRules {
 public SoffumbergoLabEditorTarget(TargetInfo Target) : base(Target) {
  Type = TargetType.Editor;
  DefaultBuildSettings = BuildSettingsVersion.Latest;
  IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
  ExtraModuleNames.Add("SoffumbergoLab");
 }
}
