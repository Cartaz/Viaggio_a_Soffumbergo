#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "LabGameMode.generated.h"

/** Spawns ALabVehicle; on non-geographic maps also builds the synthetic driving laboratory. */
UCLASS()
class ALabGameMode : public AGameModeBase {
 GENERATED_BODY()
public:
 ALabGameMode();
 virtual void BeginPlay() override;
 virtual AActor* ChoosePlayerStart_Implementation(AController* Player) override;
};

UCLASS()
class ALidarDrivingHUD : public AHUD {
 GENERATED_BODY()
public:
 virtual void DrawHUD() override;
};
