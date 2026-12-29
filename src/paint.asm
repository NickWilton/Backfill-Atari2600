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
        cpx #$FF
        bne .wipe
        lda BANK+0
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

; Note: a store to cartridge RAM must never cross a page. The 6502 reads the wrong page first, and
; reading a write address changes it.
;
; Draws Jack and the guards where they are now. A sprite moves at most three lines a frame, so it is
; enough to draw it and clear the lines it has just left. After a bigger jump the old one is
; rubbed out first. oldJack and oldGuard remember what is on screen ($F0 or more: nothing).
newY    = tmp+1
moved   = tmp+2
        subroutine
Paint   lda PAGE+3              ; the shapes
        ldx #MAXGUARDS          ; oldGuard+4 is oldJack
        lda jackY
        jsr Moved
        lda #>JackArt
        sta ptr+1
        sta ptr2+1
        lda jackArt             ; Jack's shapes don't cross a page
        sta ptr
        jsr Index
        bpl .shape0
.up0    sta SHAPE0-W,x
        inx
        iny
        bne .up0
.shape0 ldy #SPRH-1
.draw0  lda (ptr),y
        sta SHAPE0-W,x
        lda JackCol,y
        sta TINT0-W,x
        inx
        dey
        bpl .draw0
        lda #0
        ldy moved
        beq .jackOk
        bmi .jackOk
.down0  sta SHAPE0-W,x
        inx
        dey
        bne .down0
.jackOk ldx guards
        beq .none
        dex
.guard  lda guardY,x
        jsr Moved
        cmp #$F0
        bcs .gone               ; destroyed
        lda guardHas,x
        and #$80
        ora guardArt,x
        cmp OLDLOOK,x
        sta OLDLOOK-WP,x
        bne .draw
        lda moved
        beq .gone               ; just as he was
.draw
        lda TINTLO,x
        ldy guardHas,x
        bpl .plain
        clc
        adc #SPRH               ; EmberCol follows GuardCol
.plain  sta ptr2
        lda guardArt,x
        clc
        adc #<GuardArt
        sta ptr
        jsr Index
        bpl .shape1
.up1    sta SHAPE1-W,x
        inx
        iny
        bne .up1
.shape1 ldy #SPRH-1
.draw1  lda (ptr),y
        sta SHAPE1-W,x
        lda (ptr2),y
        sta TINT1-W,x
        inx
        dey
        bpl .draw1
        lda #0
        ldy moved
        beq .gone
        bmi .gone
.down1  sta SHAPE1-W,x
        inx
        dey
        bne .down1
.gone   ldx tmp
        dex
        bpl .guard
.none   lda PAGE+0
        rts

; Sprite X (4 = Jack) is going to line A -> how far it has moved, wiping it after a jump. Keeps A, X.
Moved   stx tmp
        sta newY
        sec
        sbc oldGuard,x
        sta moved
        clc
        adc #3
        cmp #7
        bcc .near
        ldy oldGuard,x
        cpy #$F0
        bcs .noOld
        tya
        eor #$FF
        adc #158                ; 157 - y (carry is clear)
        ldy #SPRH-1
        cpx #MAXGUARDS
        tax
        lda #0
.wipe   bcs .jack
        sta SHAPE1-W,x
        bcc .w
.jack   sta SHAPE0-W,x
.w      inx
        dey
        bpl .wipe
        ldx tmp
.noOld  lda #$7F                ; must be drawn
        sta OLDLOOK-WP,x
        lda #0
        sta moved
.near   lda newY
        sta oldGuard,x
        rts

; X = picture memory index of the lowest line to touch: the bottom of the sprite, or, if it has moved
; up, the bottom of where it was. Y = how far it has moved, with the N flag to match. A = 0.
Index   lda moved
        bmi .up
        lda #0
.up     clc
        adc #157
        sec
        sbc newY
        tax
        lda #0
        ldy moved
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
