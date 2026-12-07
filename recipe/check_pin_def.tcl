# Exercise the same block pin DEF export path used by LibreLane's PDN step.
read_lef pin_fixture.lef
read_def pin_fixture.def
write_def pin_export.def

set f [open pin_export.def r]
set def_text [read $f]
close $f
if {![regexp {\+ LAYER M1\s+\( -50 -50 \) \( 50 50 \)} $def_text]} {
    error "DEF export lost the block pin's layer or geometry"
}
puts "OpenDB pin DEF export OK"
