; Copies sprites into picture memory. Runs from the fixed bank because the 1 KB RAM
; takes the place of the ROM banks while it is mapped.

        subroutine
ClearShapes
        lda RAM1K
        lda #0
        ldx #LINES
.wipe   sta SHAPE0-W,x
        sta SHAPE1-W,x
        dex
        bne .wipe
        sta SHAPE0-W
        sta SHAPE1-W
        rts

; Stores ROWBUF as map row lRow, then returns to bank 0
        subroutine
StoreRow
        lda RAM1K
        lda #ROWS-1
        sec
        sbc tmp                 ; lRow
        tay
        lda #<PFTAB
        sta ptr2
        lda #>(PFTAB-W)
        sta ptr2+1
        ldx #0
.table  lda ROWBUF,x
        sta (ptr2),y
        inx
        lda ptr2                ; next table, six to a page
        clc
        adc #ROWS
        sta ptr2
        bne .last
        lda #<PFTAB
        sta ptr2
        inc ptr2+1
.last   cpx #24                 ; the final four live in the 256-byte page
        bne .more
        lda #<PFTAB6
        sta ptr2
        lda #>(PFTAB6-WP)
        sta ptr2+1
.more   cpx #28
        bne .table
        lda BANK+0
        rts

        subroutine
Paint   lda RAM1K
        lda PAGE+3              ; the shapes
        lda #157
        sec
        sbc oldJack
        tax
        ldy #SPRH-1
        lda #0
.wipe0  sta SHAPE0-W,x
        inx
        dey
        bpl .wipe0
        ldx guards
        beq .noOld
        dex
.old    stx tmp
        lda #157
        sec
        sbc oldGuard,x
        tax
        ldy #SPRH-1
        lda #0
.wipe1  sta SHAPE1-W,x
        inx
        dey
        bpl .wipe1
        ldx tmp
        dex
        bpl .old
.noOld

        lda #>JackArt
        sta ptr+1
        lda jackArt
        clc
        adc #<JackArt
        sta ptr
        bcc .nc0
        inc ptr+1
.nc0    lda jackY
        sta oldJack
        eor #$FF
        clc
        adc #158                ; 157 - y
        tax
        ldy #SPRH-1
.draw0  lda (ptr),y
        sta SHAPE0-W,x
        lda JackCol,y
        sta TINT0-W,x
        inx
        dey
        bpl .draw0

        ldx guards
        beq .none
        dex
.guard  stx tmp
        lda #>GuardArt
        sta ptr+1
        lda guardArt,x
        clc
        adc #<GuardArt
        sta ptr
        bcc .nc1
        inc ptr+1
.nc1    lda guardY,x
        sta oldGuard,x
        eor #$FF
        clc
        adc #158
        tax
        ldy #SPRH-1
.draw1  lda (ptr),y
        sta SHAPE1-W,x
        lda GuardCol,y
        sta TINT1-W,x
        inx
        dey
        bpl .draw1
        ldx tmp
        dex
        bpl .guard
.none   lda PAGE+0
        rts

; Makes the queued background changes. Needs the 1 KB RAM and page 0.
        subroutine
ApplyEdits
        ldx edits
        beq .none
        ldy #0
.edit   dex
        lda EDLO,x
        sta ptr
        sta ptr2
        lda EDHI,x
        sta ptr+1
        sec
        sbc #>W                 ; the write address
        cmp #$F5                ; page 0's write port is only one page below
        bne .big
        lda #>(PFTAB6-WP)
.big    sta ptr2+1
        lda (ptr),y
        and EDAND,x
        ora EDOR,x
        sta (ptr2),y
        txa
        bne .edit
        stx edits
.none   rts
