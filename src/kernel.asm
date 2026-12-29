; The screen. Every scanline of the map is cycle-exact: nothing here may change
; length without redoing the counts in the margin (cycles since the line began).
;
; X = 13 - map row, Y = 167 - scanline.
; Jack is sprite 0 (delayed, so it changes when sprite 1 is written).
; All guards share sprite 1, which is moved during the blank line 11 of each row.

; One normal scanline. {1} pattern, {2} 0: colour value {3}, 1: colour table {3}
        mac bgline
        if {2}
        lda {3},x               ; 4
        sta COLUPF              ; 7
        else
        lda #{3}                ; 2
        sta COLUPF              ; 5
        endif
        lda SHAPE1,y
        sta GRP1                ; 12 (14)
        pfaddr {1},0
        lda pfAddr,x
        sta PF1                 ; 19 (21)
        pfaddr {1},1
        lda pfAddr,x
        sta PF2                 ; 26 (28)
        dey                     ; 28 (30)
        lda SHAPE0,y
        sta GRP0                ; 35 (37)
        if {2}
        sleep 4
        else
        sleep 6
        endif                   ; 41
        bgright {1}             ; 76
        endm

; The right half of a scanline, from cycle 41 to the end
        mac bgright
        pfaddr {1},2
        lda pfAddr,x
        sta PF2                 ; 48, must land between 47.4 and 49.3
        pfaddr {1},3
        lda pfAddr,x
        sta PF1                 ; 55
        lda TINT0,y             ; 59
        sleep 7                 ; 66
        sta COLUP0              ; 69
        lda TINT1,y             ; 73
        sta COLUP1              ; 76
        endm

; Pieces of the blank line's work, in any order that keeps DEX before the PF writes
        mac doLeft              ; 14: left half of the next line, invisible for now
        pfaddr 0,0
        lda pfAddr,x
        sta PF1
        pfaddr 0,1
        lda pfAddr,x
        sta PF2
        endm
        mac doNudge             ; 7
        lda NUDGE,x
        sta HMP1
        endm
        mac doJack              ; 9
        dey
        lda SHAPE0,y
        sta GRP0
        endm
        mac toRow               ; 14, from cycle 62
        lda TINT0,y             ; 66
        sta COLUP0              ; 69
        lda TINT1,y             ; 73
        jmp rowTop              ; 76
        endm

; Entry points for the blank line. Each starts at cycle 18 and ends at 76.
; They differ only in when the guard sprite is strobed.
move0   doJack                  ; 27
        sta RESP1               ; 30
        dex
        doLeft
        doNudge                 ; 53
        sleep 9                 ; 62
        toRow
move1   doJack
        dex
        sleep 3                 ; 32
        sta RESP1               ; 35
        doLeft
        doNudge                 ; 56
        sleep 6
        toRow
move2   dex
        doLeft
        sleep 3                 ; 37
        sta RESP1               ; 40
        doJack
        doNudge                 ; 56
        sleep 6
        toRow
move3   doJack
        dex
        doNudge                 ; 36
        sleep 6                 ; 42
        sta RESP1               ; 45
        doLeft                  ; 59
        sleep 3
        toRow
move4   doJack
        dex
        doLeft                  ; 43
        sleep 4                 ; 47
        sta RESP1               ; 50
        doNudge                 ; 57
        sleep 5
        toRow
move5   doJack
        dex
        doLeft
        doNudge                 ; 50
        sleep 2                 ; 52
        sta RESP1               ; 55
        sleep 7
        toRow
move6   doJack
        dex
        doLeft
        doNudge                 ; 50
        sleep 7                 ; 57
        sta RESP1               ; 60
        sleep 2
        toRow
move7   doJack
        dex
        doLeft
        doNudge                 ; 50
        sleep 8                 ; 58
        lda TINT0,y             ; 62
        sta RESP1               ; 65
        sta.w COLUP0            ; 69
        lda TINT1,y             ; 73
        jmp rowTop              ; 76
moveNone doJack
        dex
        doLeft
        doNudge                 ; 50
        sleep 12
        toRow

; ---- one tile row, lines 0 to 10 -------------------------------------------
rowTop  sta HMOVE               ; 3
        sta COLUP1              ; 6
        lda CapLight,x
        sta COLUPF              ; 13
        lda SHAPE1,y
        sta GRP1                ; 20
        dey
        lda SHAPE0,y
        sta GRP0                ; 29
        sleep 12                ; 41
        bgright 0
        bgline 1,0,CREAM        ; line 1: ladder, rope, bedrock
        bgline 2,1,CapDark      ; 2
        bgline 2,1,CapDark      ; 3
        bgline 3,0,CREAM        ; 4
        bgline 4,0,CLAY1        ; 5
        bgline 4,0,CLAY2        ; 6
        bgline 5,0,CREAM        ; 7
        bgline 6,0,CLAY3        ; 8
        bgline 6,0,CLAY4        ; 9
        bgline 3,0,CREAM        ; 10
rowGap  lda #0                  ; line 11, always blank
        sta COLUPF              ; 5
        lda SHAPE1,y
        sta GRP1                ; 12
        rts                     ; 18, to one of the entry points above

; Draws the whole map: one blank line, then 168. Leaves partway through the last one.
        subroutine
DrawMap tsx
        stx saveS
        ldx #STACK
        txs
        lda #1
        sta VDELP0
        lda #0
        sta VBLANK
        sta WSYNC
        ldx #12                 ; 2
MapWait dex
        bne MapWait               ; 61
        samepage MapWait
        ldx #ROWS               ; 63
        ldy #LINES              ; 65
        sleep 8                 ; 73
        jmp rowGap              ; 76

mapDone lda #0                  ; the last row jumps here instead
        sta GRP1
        sta GRP0
        sta GRP1
        sta PF1
        sta PF2
        sta VDELP0
        ldx saveS
        txs
        rts

; Cap colours, in 13 - row order: violet at the bottom, then blue, then teal
CapLight .byte $68,$68,$68,$68,$8A,$8A,$8A,$8A,$AA,$AA,$AA,$AA,$AA,$AA
CapDark  .byte $62,$62,$62,$62,$84,$84,$84,$84,$A4,$A4,$A4,$A4,$A4,$A4
