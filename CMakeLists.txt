cmake_minimum_required(VERSION 3.24)
project(TheSimsBustinAgain VERSION 0.1.0 LANGUAGES C CXX)
option(SIMS_BOOTSTRAP_ONLY "Build ROM-free local preparation launcher only" OFF)
if(SIMS_BOOTSTRAP_ONLY)
    include("${CMAKE_CURRENT_SOURCE_DIR}/bootstrap/CMakeLists.txt")
    return()
endif()

set(SIMS_ACHIEVEMENTS_VERSION "" CACHE STRING "Catalog release version (empty for local development)")
set(RL_ACH_RETROACHIEVEMENTS OFF CACHE BOOL "Only RecompLauncher achievements" FORCE)
add_subdirectory(external/RecompAchievements/sdk EXCLUDE_FROM_ALL)

set(GBARECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/external/gbarecomp"
    CACHE PATH "Path to the pinned GBARecomp checkout")
set(RECOMP_UI_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/external/recomp-ui"
    CACHE PATH "Path to the pinned recomp-ui checkout")

if(NOT EXISTS "${GBARECOMP_ROOT}/CMakeLists.txt")
    message(FATAL_ERROR "GBARECOMP_ROOT does not point to a GBARecomp checkout")
endif()
if(NOT EXISTS "${RECOMP_UI_ROOT}/recomp_ui.cmake")
    message(FATAL_ERROR "RECOMP_UI_ROOT does not point to a recomp-ui checkout")
endif()

# Player runs should not spawn a compiler on a missing static RAM entry.
# Coverage misses remain loud and counted; this does not qualify them as AOT.
option(SIMS_RUNTIME_RECOMPILATION "Allow development runtime overlay compilation" OFF)
set(GBARECOMP_SELFHEAL_RECOMPILE_DEFAULT "${SIMS_RUNTIME_RECOMPILATION}"
    CACHE BOOL "Title-controlled runtime overlay compilation policy" FORCE)
include("${GBARECOMP_ROOT}/cmake/GbaGame.cmake")
set(SIMS_RECOMP_CONFIG "${CMAKE_CURRENT_SOURCE_DIR}/config/sims_rev0.toml"
    CACHE FILEPATH "Reviewed Sims recompilation config (override for isolated comparisons)")
set(SIMS_RECOMP_OVERLAYS "" CACHE STRING "Project-relative reviewed metadata overlays")
option(SIMS_BIOS_FREE "Use native BIOS services without linking original firmware" OFF)
if(SIMS_BIOS_FREE)
    if(GBARECOMP_EXECUTION_PROFILE STREQUAL "lle" OR GBARECOMP_BIOS)
        message(FATAL_ERROR "SIMS_BIOS_FREE requires HLE/qa-stop and an empty GBARECOMP_BIOS")
    endif()
    # Also clear stale firmware source paths when reconfiguring an old build.
    set(GBARECOMP_GENERATED_BIOS_DIR "${CMAKE_BINARY_DIR}/bios-free-no-firmware"
        CACHE PATH "BIOS-free builds must not link generated firmware" FORCE)
    if(EXISTS "${GBARECOMP_GENERATED_BIOS_DIR}/bios_recompiled.cpp")
        message(FATAL_ERROR "Unexpected firmware sources in BIOS-free output path")
    endif()
endif()

# GBARECOMP_ROM, GBARECOMP_BIOS and GBARECOMP_RECOMPILER are explicit local
# inputs. They are never copied into Git or packaged into a release.
gbarecomp_add_game(TheSimsBustinAgain
    CONFIG "${SIMS_RECOMP_CONFIG}"
    CONFIG_OVERLAYS ${SIMS_RECOMP_OVERLAYS}
    RUNTIME_CONFIG game.toml
    SYMBOLS out/symbols/sims_rev0_symbols.tsv
    SOURCES
        src/game_entry.cpp
        src/discord_presence.cpp
        src/achievements.cpp
    WINDOW_TITLE "The Sims: Bustin' Again"
)
target_link_libraries(TheSimsBustinAgain PRIVATE rl_achievements)
target_compile_definitions(TheSimsBustinAgain PRIVATE SIMS_ACHIEVEMENTS_VERSION="${SIMS_ACHIEVEMENTS_VERSION}")
target_compile_definitions(TheSimsBustinAgain PRIVATE SIMS_BIOS_FREE=$<BOOL:${SIMS_BIOS_FREE}>)
target_compile_definitions(gbarecomp_runtime PRIVATE SIMS_GAME_WINDOW_STYLE=1)
target_include_directories(gbarecomp_runtime PRIVATE
    "${RECOMP_UI_ROOT}/src/third_party")
# Stage actual runtime settings, rebasing local inputs for Explorer launches.
# The pinned engine initially copies analysis CONFIG into RUNTIME_CONFIG.
find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)
set(SIMS_LAUNCHER_ARTWORK "" CACHE FILEPATH "Optional owner artwork, staged locally and never committed")
set(SIMS_TITLE_WORDMARK "${CMAKE_CURRENT_SOURCE_DIR}/assets/branding/title-wordmark.png"
    CACHE FILEPATH "Optional private title-screen logo, never committed")
set(_launcher_stage_args --output "${CMAKE_CURRENT_BINARY_DIR}" --rom "${GBARECOMP_ROM}")
if(SIMS_LAUNCHER_ARTWORK)
    list(APPEND _launcher_stage_args --artwork "${SIMS_LAUNCHER_ARTWORK}")
endif()
if(EXISTS "${SIMS_TITLE_WORDMARK}")
    list(APPEND _launcher_stage_args --title-wordmark "${SIMS_TITLE_WORDMARK}")
endif()
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/game.toml")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS
    "${CMAKE_CURRENT_SOURCE_DIR}/scripts/stage-launcher.py"
    "${CMAKE_CURRENT_SOURCE_DIR}/scripts/svg_icon.py"
    "${CMAKE_CURRENT_SOURCE_DIR}/assets/launcher/github.svg"
    "${CMAKE_CURRENT_SOURCE_DIR}/assets/launcher/theme_game.ini"
    "${SIMS_TITLE_WORDMARK}")
execute_process(COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/scripts/stage-launcher.py"
    ${_launcher_stage_args} RESULT_VARIABLE _launcher_stage_result)
if(NOT _launcher_stage_result EQUAL 0)
    message(FATAL_ERROR "Launcher staging failed")
endif()
set(_launcher_stage_args --output "$<TARGET_FILE_DIR:TheSimsBustinAgain>" --rom "${GBARECOMP_ROM}")
if(SIMS_LAUNCHER_ARTWORK)
    list(APPEND _launcher_stage_args --artwork "${SIMS_LAUNCHER_ARTWORK}")
endif()
if(EXISTS "${SIMS_TITLE_WORDMARK}")
    list(APPEND _launcher_stage_args --title-wordmark "${SIMS_TITLE_WORDMARK}")
endif()
add_custom_command(TARGET TheSimsBustinAgain POST_BUILD
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/scripts/stage-launcher.py"
        ${_launcher_stage_args} VERBATIM)

# Keep both the launcher binding editor and the runtime on the same GBA pad
# table. The alternate cardinal bindings make the Xbox left stick act as a
# second D-pad source while preserving the physical D-pad defaults.
target_include_directories(gbarecomp_runtime BEFORE PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/src")
target_include_directories(TheSimsBustinAgain_launcher BEFORE PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/src")
target_compile_definitions(TheSimsBustinAgain_launcher PRIVATE
    RECOMP_UI_CUSTOM_SHELL_HEADER="sims_launcher_shell.h" RECOMP_UI_CUSTOM_CHROME=1)
