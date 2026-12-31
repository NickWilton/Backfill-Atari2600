; A 48-pixel picture made from both sprites: the status bar and the title's logo.
; {1} name, {2} six tables of {3} bytes and {4} the colour of each line, all of them bottom line first.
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
        lda {4}+{3}-1
        sta COLUP0
        sta COLUP1              ; 27 (29)
        sleep 7                 ; 36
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
        ldy hudRow
        lda {4}-1,y             ; the colour of the next line. (Not with Y = $FF at the end: that would take one more cycle, and
        sta COLUP0              ; the guards would think at other times)
        sta.w COLUP1            ; 68
        dec hudRow              ; 73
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
