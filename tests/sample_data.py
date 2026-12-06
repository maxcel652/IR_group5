"""The 3-document sample from the project brief. Everyone tests on this first,
because the right answers can be worked out by hand."""

SAMPLE_DOCS = """.I 1
.T
experimental investigation of the aerodynamics of a wing in a slipstream
.A
brenckman,m.
.B
j. ae. scs. 25, 1958, 324.
.W
an experimental study of a wing in a propeller slipstream was made in order to
determine the spanwise distribution of the lift increase due to slipstream.
.I 2
.T
simple shear flow past a flat plate in an incompressible fluid of small viscosity
.A
ting-yili
.B
department of aeronautical engineering, rensselaer polytechnic institute
.W
in the study of high-speed viscous flow past a two-dimensional body it is usually
necessary to consider a curved shock wave emitting from the nose of the body.
.I 3
.T
the boundary layer in simple shear flow past a flat plate
.A
m. b. glauert
.B
department of mathematics, university of manchester
.W
the boundary-layer equations are presented for steady incompressible flow with
no pressure gradient.
"""

SAMPLE_QUERIES = """.I 001
.W
what similarity laws must be obeyed when constructing aeroelastic models
of heated high speed aircraft .
.I 002
.W
what are the structural and aeroelastic problems associated with flight
of high speed aircraft .
.I 004
.W
what problems of heat conduction in boundary layer flow past a flat plate exist .
"""

SAMPLE_QRELS = """1 2 2
2 1 3
3 3 1
3 2 2
"""
