; A 48-pixel picture made from both sprites: the status bar and the title's logo.
; {1} name, {2} six tables of {3} bytes, bottom line first, {4} 1 for a colour on each line, from {5}.
; Takes 4 lines more than the picture. The tables must not cross a page.
        mac barkernel
{1}     sta WSYNC
        lda #3
        sta NUSIZ0
        sta NUSIZ1
        sta VDELP0
        sta VDELP1
        lda #0
        sta REFP0
        if {4}
        lda {5}+{3}-1
        else
        lda #HUDCOL
        endif
        sta COLUP0
        sta COLUP1              ; 27 (29)
        if {4}
        sleep 7
        else
        sleep 9
        endif                   ; 36
        sta RESP0               ; 39
        sta RESP1               ; 42
        lda #$E0
        sta HMP0
        lda #$F0
        sta HMP1
        sta WSYNC
        sta HMOVE
        sta WSYNC
        ldy #{3}-1
        sty hudRow
        sta WSYNC
        sleep 3
{1}Line lda {2},y
        sta GRP0                ; 10
        lda {2}+{3},y
        sta GRP1                ; 17
        lda {2}+2*{3},y
        sta GRP0                ; 24
        lda {2}+5*{3},y
        sta hudTmp              ; 31
        ldx {2}+4*{3},y         ; 35
        lda {2}+3*{3},y         ; 39
        ldy hudTmp              ; 42
        sta GRP1                ; 45
        stx GRP0                ; 48
        sty GRP1                ; 51
        sta GRP0                ; 54
        dec hudRow              ; 59
        if {4}
        ldy hudRow
        lda {5},y
        sta COLUP0
        sta.w COLUP1
        else
        sleep 14
        endif                   ; 73
        ldy hudRow              ; 76
        bpl {1}Line               ; 79, cycle 3 of the next line
        samepage {1}Line
{1}End  lda #0
        sta GRP0
        sta GRP1
        sta GRP0
        sta NUSIZ0
        sta NUSIZ1
        sta VDELP0
        sta VDELP1
        rts
        endm
