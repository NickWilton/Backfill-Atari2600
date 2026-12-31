; Unpacks a level into the tile map and the background tables.

; Which line patterns each tile lights: bit n = pattern n
TileLines
        .byte $00               ; empty
        .byte $55               ; stone
        .byte $7F               ; bedrock
        .byte $2A               ; ladder
        .byte $02               ; rope
        .byte $60               ; ember: a glowing top on a dark coal
        .byte $15               ; false stone: stone without its bottom line, for those who look closely
        .byte $00               ; exit ladder, hidden
; Each column's register (0 PF1 left, 1 PF2 left, 2 PF2 right, 3 PF1 right) and bit
ColReg  .byte 0,0,0,0,0,0, 1,1,1,1,1,1,1,1, 2,2,2,2,2,2,2,2, 3,3,3,3,3,3
ColBit  .byte $20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20,$40,$80
        .byte $80,$40,$20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20

lRow    = tmp
lCol    = tmp+1
lByte   = tmp+2
lRun    = tmp+3                 ; how many more guesses are right (see unpack.asm)
lMask   = tmp+4
lSlot   = tmp+5
lCell   = tmp+6                 ; index into the tile map page
lBits   = tmp+7                 ; packed bits that haven't been used yet
lSave   = hudTmp

        ifconst ENDING
FirstText .byte CH_L,0,1,CH_SPACE,0,0,0,0,0,CH_SPACE,CH_X,3
        else
FirstText .byte CH_L,0,1,CH_L,0,0,0,0,0,CH_SPACE,CH_X,3    ; L01 00000 X3, as KeepBest leaves it for the title
        endif

        subroutine
LoadLevel
        lda PAGE+3
        lda jackDead
        cmp #FINISHED
        beq .out
        lda #0                  ; Reset or Select during a crossing
        sta LIGHT-WP
.out    jsr FarBetween          ; the title, tunes and so on; then LEVEL is the one to load
        lda PAGE+3
        lda LIGHT
        beq .load
        jsr FarText
        lda PAGE+3
        lda LIGHT
        bmi LoadLevel           ; the game is over: now Between goes to the title
.load   lda #0
        sta lRow
        sta lCell
        beq .set
StartLevel
        jsr ClearShapes
        lda #$80                ; start a level
        jmp LevelCall
.set    sta embers
        sta jackDead
        sta jackDir
        sta jackFlip
        sta digTime
        sta edits
        lda #ART_STAND
        sta jackArt
        lda #$FF
        sta exitCol
        sta exitRow
        sta tRow
        ldx #MAXGUARDS
.blank  sta oldGuard,x          ; nothing drawn yet, Jack included
        dex
        bpl .blank
        jsr BlackFrame
        jsr StartLevel
.row    jsr BlackFrame
        lda PAGE+0
        lda #0
        ldx #27
        stx lCol
.wipe   sta ROWBUF-WP,x
        dex
        bpl .wipe
        inx
        stx lCol
.tile   jsr LevelTile           ; A = tile
        ldx lRow
        ldy LMapPage,x
        ldx PAGE,y
        ldx lCell
        sta TILEMAP-WP,x
        inc lCell
        ldx PAGE+0
        cmp #T_EMBER
        bne .notEmber
        inc embers
.notEmber
        cmp #T_EXIT
        bne .notExit
        ldx lCol
        stx exitCol
        ldx lRow
        stx exitRow
.notExit
        tax
        lda TileLines,x
        sta lMask
        ldx lCol
        lda ColReg,x
        sta lSlot
.lines  lsr lMask
        bcc .next
        ldy lSlot
        lda ROWBUF,y
        ora ColBit,x
        sta ROWBUF-WP,y
.next   lda lSlot
        clc
        adc #4
        sta lSlot
        lda lMask
        bne .lines
        inc lCol
        lda lCol
        cmp #COLS
        bne .tile
        jsr StoreRow
        ldx lRow                ; now the ladders in the row above can be marked. Row 12 has to wait: the frame of the
        dex                     ; last row has the guards to do too
        bmi .first
        cpx #ROWS-2
        beq .first
        stx lRow
        jsr MarkLadders
        inc lRow
.first  inc lRow
        lda lRow
        cmp #7
        bne .same
        ldx #0
        stx lCell
.same   cmp #ROWS
        beq .people
        jmp .row
.people jsr LevelFive           ; after the map: Jack's column and row, then up to four guards
        asl
        asl
        sta jackX
        jsr LevelFive
        tax
        lda LRowTop,x
        sta jackY
        ldx #0
.guard  stx lSave
        jsr LevelSeven          ; column * 4 + kind, which GuardSetUp takes out
        ldx lSave
        cmp #$7F
        beq .last
        sta guardX,x
        jsr LevelFive
        ldx lSave
        sta guardLo,x
        sta guardHi,x
        tay
        lda LRowTop,y
        sta guardY,x
        lda #0
        sta guardState,x        ; G_ARRIVED
        sta guardHas,x
        sta guardArt,x
        lda #$FF
        sta guardPlan,x
        inx
        cpx #MAXGUARDS
        bne .guard
.last   stx guards
        jsr BlackFrame
        lda #ROWS-2             ; the bottom row is bedrock
        sta lRow
        jsr MarkLadders
        lda PAGE+3
        lda #WAITMOVE           ; everybody waits for Jack's first move
        ldx LIGHT
        beq .hold
        ora #LIGHTS             ; and for the lights
.hold   sta lSave
        lda PLACE
        beq .look
        lda #LOOKSIZE
.look   clc
        adc #LOOKSIZE-1
        tay
        lda PAGE+0
        ldx #LOOKSIZE-1
.colour lda Looks,y             ; the colours of this place
        bit lSave
        bpl .lit
        lda #0
.lit    cpx #5
        bcs .cap
        sta LOOK-WP,x
        bcc .got
.cap    sta CAPS-5-WP,x
.got    dey
        dex
        bpl .colour
        jsr BlackFrame
        lda lSave               ; setting up the game has to fit into this frame too
        sta hold
        rts

; Waits for the end of the last frame and starts a new one with nothing in it but sound
        subroutine
BlackFrame
        lda INTIM
        bne BlackFrame
        lda #2
        sta WSYNC
        sta VSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta WSYNC
        sta VSYNC
        sta WSYNC
        sta WSYNC
        lda #20
        sta TIM1024T
        inc frame
        lda frame
        lsr
        bcs .rts
        lda PAGE+3
        jmp SoundTick
.rts    rts

; Marks the ladder tiles in row lRow where a guard can step off to one side: the space there is open, and
; there is something in it or under it to hold him. So the row below has to be there already
        subroutine
MarkLadders
        lda #COLS-1
        sta lCol
.tile   ldx lCol
        ldy lRow
        jsr LGetTile
        cmp #T_LADDER
        beq .ladder
        cmp #T_EXIT
        bne .next
.ladder sta lMask
        ldx lCol
        inx
        jsr Side
        bcs .mark
        ldx lCol
        dex
        jsr Side
        bcc .next
.mark   lda lMask
        ora #STEPOFF
        ldx lCol
        ldy lRow
        jsr LPut
.next   dec lCol
        bpl .tile
        rts

; Carry set if column X of row lRow is open and holds whoever steps in
Side    stx lSlot
        ldy lRow
        jsr LGetTile
        cmp #T_LADDER
        beq .yes
        cmp #T_ROPE
        beq .yes
        cmp #T_STONE
        beq .no
        cmp #T_BED
        beq .no
        ldx lSlot
        ldy lRow
        iny
        jsr LGetTile
        cmp #T_EMPTY
        beq .no
        cmp #T_LADDER+1
        bcs .no
.yes    sec
        rts
.no     clc
        rts

LPut    pha
        txa
        clc
        adc LMapBase,y
        ldx LMapPage,y
        ldy PAGE,x
        tax
        pla
        sta TILEMAP-WP,x
        rts

        mapreading L

        include "art.inc"

; X = where the look of this place begins in Looks, A = what glows there. Page 3 is selected
        subroutine
Here    ldx #0
        lda PLACE
        beq .boiler
        ldx #LOOKSIZE
        lda #BELLY1
        rts
.boiler lda #BELLY0
        rts
