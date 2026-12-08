cmake_minimum_required(VERSION 3.24)
project(TheSimsBustinAgain VERSION 0.1.0 LANGUAGES C CXX)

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
    WINDOW_TITLE "The Sims: Bustin' Again"
)

# Keep both the launcher binding editor and the runtime on the same GBA pad
# table. The alternate cardinal bindings make the Xbox left stick act as a
# second D-pad source while preserving the physical D-pad defaults.
target_include_directories(gbarecomp_runtime BEFORE PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/src")
target_include_directories(TheSimsBustinAgain_launcher BEFORE PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/src")
