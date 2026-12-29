; "Is the whole way free?" Used by the guards when they move and when they choose where to go.
;
; {1} goes in front of every name. {2} = the row he is on, {3} = the column to look at,
; {4} = a spare byte, {5} = the column for a fall. `who` is the guard, and `spare` is how many timer
; steps must be left over: with no time for a long look the answer is "not now".
; Each routine returns carry set if every row on the way is free of other guards, and Y = the last
; row of the move. They change A and X.
        mac rowscans

; Up a ladder to its top, or to the first rung where he can step off
        subroutine
{1}RunUp
        lda #0                  ; how far up is free of other guards?
        sta rMax
        ldy guards
        dey
.other  cpy who
        beq .next
        lda guardHi,y
        cmp {2}
        bcs .next
        adc #1
        cmp rMax
        bcc .next
        sta rMax
.next   dey
        bpl .other
        ldy {2}
        dey
        jsr {1}Offset
.up     cpy rMax
        bcc .no
        lda INTIM
        cmp spare
        bcc .no
        lda TILEMAP,x
        cmp #T_LADDER           ; a rung with a step-off mark is not equal either
        bne .top
        tya
        beq .yes
        dey
        txa
        sec
        sbc #COLS
        bcs .same
        lda PAGE+1              ; from row 7 to row 6
        txa
        clc
        adc #6*COLS
.same   tax
        jmp .up
.top    cmp #T_STONE            ; a ladder may end under a stone
        beq .under
        cmp #T_BED
        bne .yes
.under  iny
.yes    sec
        rts
.no     clc
        rts

; Down a ladder to its foot, or to the first rung where he can step off
        subroutine
{1}RunDown
        lda #ROWS-1
        sta rMax
        ldy guards
        dey
.other  cpy who
        beq .next
        lda {2}
        cmp guardLo,y
        bcs .next
        lda guardLo,y
        sbc #0                  ; carry is clear: minus one
        cmp rMax
        bcs .next
        sta rMax
.next   dey
        bpl .other
        ldy {2}
        iny
        jsr {1}Offset
.down   cpy rMax
        beq .room
        bcs .no
.room   lda INTIM
        cmp spare
        bcc .no
        lda TILEMAP,x
        cmp #T_LADDER
        bne .yes
        iny
        cpy #ROWS
        beq .last
        txa
        clc
        adc #COLS
        cpy #7
        bne .same
        lda PAGE+2              ; from row 6 to row 7
        lda {3}
.same   tax
        lda TILEMAP,x
        and #TILE
        cmp #T_LADDER
        beq .down               ; otherwise the ladder goes no further
.last   dey
.yes    sec
        rts
.no     clc
        rts

; Into column {5} at row rRow, and falling from there to wherever he lands
        subroutine
{1}Land lda #ROWS-1
        sta rMax
        ldy guards
        dey
.other  cpy who
        beq .next
        lda guardLo,y
        cmp rRow
        bcc .next
        sbc #1
        cmp rMax
        bcs .next
        sta rMax
.next   dey
        bpl .other
        ldy rRow
        cpy rMax
        beq .room
        bcs .no
.room   lda {5}
        clc
        adc {1}MapBase,y
        sta {4}
        ldx {1}MapPage,y
        lda PAGE,x
        ldx {4}
        lda TILEMAP,x
        and #TILE
        tax
        lda {1}Stay,x
        bne .landed
.down   lda INTIM
        cmp spare
        bcc .no
        beq .no
        iny
        cpy #ROWS
        beq .above
        lda {4}
        clc
        adc #COLS
        cpy #7
        beq .page
.read   sta {4}
        tax
        lda TILEMAP,x
        and #TILE
        tax
        lda {1}Falls,x
        beq .down
        lsr
        bcc .landed
.above  dey
.landed cpy rMax
        beq .yes
        bcs .no
.yes    sec
        rts
.no     clc
        rts
.page   lda PAGE+2
        lda {5}
        jmp .read

; X = where column {3}, row Y is in the map page, which is selected. Keeps Y.
{1}Offset
        lda {1}MapBase,y
        clc
        adc {3}
        sta {4}
        ldx {1}MapPage,y
        lda PAGE,x
        ldx {4}
        rts

; Tiles:       empty stone bedrock ladder rope ember false exit hole plugged
{1}Stay .byte    0,  0,    0,      1,    1,   0,    0,    0,   1,   0   ; holds him when he is in it
{1}Falls .byte   0,  1,    1,      1,    2,   0,    0,    0,   2,   1   ; 1 stops above it, 2 in it
        endm
