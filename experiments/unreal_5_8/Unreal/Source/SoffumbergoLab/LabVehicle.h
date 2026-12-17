#pragma once
#include "CoreMinimal.h"
#include "WheeledVehiclePawn.h"
#include "ChaosVehicleWheel.h"
#include "GameFramework/GameModeBase.h"
#include "LabVehicle.generated.h"

UCLASS()
class ULabFrontWheel : public UChaosVehicleWheel {
 GENERATED_BODY()
public:
 ULabFrontWheel();
};
UCLASS()
class ULabRearWheel : public UChaosVehicleWheel {
 GENERATED_BODY()
public:
 ULabRearWheel();
};
UCLASS()
class ALabVehicle : public AWheeledVehiclePawn {
 GENERATED_BODY()
public:
 ALabVehicle();
 virtual void BeginPlay() override;
 virtual void Tick(float Delta) override;
 virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
 virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
 void Throttle(float Value);
 void Brake(float Value);
 void Steer(float Value);
 void CameraNext();
 UPROPERTY() TArray<TObjectPtr<class UCameraComponent>> Cameras;
 UPROPERTY() TObjectPtr<class UPhysicsAsset> LabPhysicsAsset;
 UPROPERTY() TObjectPtr<class UPoseableMeshComponent> Visual;
 UPROPERTY() TArray<TObjectPtr<class USkeletalMeshComponent>> Occupants;
 TArray<FTransform> WheelReferences;
 int32 CameraIndex = 0;
 double Elapsed = 0, SampleClock = 0;
 float Gas = 0, Braking = 0, Steering = 0;
 FVector PreviousVelocity = FVector::ZeroVector;
 bool bReadyForSimulation = false;
 FString Csv;
 FString RunId;
 TArray<TArray<double>> InputKeys;
 double Duration = 0;
 int64 StepCount = 0;
 double StartedWall = 0, LastWall = 0, PhysicsDelta = 0;
 FString LoadName=TEXT("full");
 float VehicleMass=1605;
 FVector CentreOfMassUE=FVector(19.401869,-1.576604,147.436137);
 FVector DiagonalInertiaUE=FVector(6134.254714,7338.221367,1841.259973)*10000;
 bool bCaptured=false;
 bool bCompleted=false;
 double BenchmarkSeconds=0;
 FString FrameCsv;
 uint64 PeakProcessMemory=0;
 int64 TextureAllocation=0;
 double LastMemorySample=0;
};
UCLASS()
class ALabGameMode : public AGameModeBase {
 GENERATED_BODY()
public:
 ALabGameMode();
 virtual void BeginPlay() override;
};
