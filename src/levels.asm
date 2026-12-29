; Unpacks a level into the tile map and the background tables.

; Which line patterns each tile lights: bit n = pattern n
TileLines
        .byte $00               ; empty
        .byte $55               ; stone
        .byte $7F               ; bedrock
        .byte $2A               ; ladder
        .byte $02               ; rope
        .byte $70               ; ember
        .byte $55               ; false stone looks like stone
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
lBits   = tmp+3
lMask   = tmp+4
lSlot   = tmp+5
lCell   = tmp+6                 ; index into the tile map page
lBank   = tmp+7                 ; which of the two level banks
lSave   = hudTmp

FirstText .byte 10,0,1,12,0,0,0,0,0,12,11,3    ; L01 00000 X3
LevelLo
.n      set 0
        repeat 12
        .byte <($F000+.n*157)
.n      set .n+1
        repend
LevelHi
.n      set 0
        repeat 12
        .byte >($F000+.n*157)
.n      set .n+1
        repend

; Copies the sprite shapes into cartridge RAM, once at power-on
        subroutine
PowerOn lda #0
        tax
.chip   sta $00,x               ; the video chip
        inx
        cpx #$2D
        bne .chip
        ldx #varsEnd-$80
.vars   sta $80-1,x
        dex
        bne .vars
        lda #2
        sta VBLANK
        lda #1
        sta CTRLPF              ; mirrored background
        sta TIM64T
        lda PAGE+3
        ldx #ARTSIZE-1
.shape  lda ArtRom,x
        sta JackArt-WP,x
        dex
        cpx #$FF
        bne .shape
        ldx #FRONTSIZE-1
        lda #0
.front  sta OLDLOOK-WP,x
        dex
        bpl .front
        ifconst FIRSTLEVEL      ; make play LEVEL=6
        lda #FIRSTLEVEL-1
        sta START-WP
        endif
        ifconst ENDING          ; make play ENDING=1: as if level 24 had just been finished
        lda #LEVELS-1
        sta LEVEL-WP
        lda #FINISHED
        sta jackDead
        endif
        ldx #11
.text   lda FirstText,x
        sta TEXT-WP,x
        dex
        bpl .text
        lda PAGE+0
        lda #0
        ldx #4
.best   sta BEST-WP,x
        dex
        bpl .best
        rts

        subroutine
LoadLevel
        jsr FarBetween          ; the title, tunes and so on; then LEVEL is the one to load
        lda PAGE+3
        ldy #0
        lda LEVEL
        cmp #12
        bcc .bank
        sbc #12
        iny
.bank   sty lBank
        tax
        lda LevelLo,x
        sta ptr
        lda LevelHi,x
        sta ptr+1
        lda #0
        sta lRow
        sta lBits
        sta lCell
        sta embers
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
        jsr ClearShapes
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
.tile   jsr NextTile            ; A = tile
        ldx lRow
        ldy RowPage,x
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
        inc lRow
        lda lRow
        cmp #7
        bne .same
        ldx #0
        stx lCell
.same   cmp #ROWS
        bne .row
        jsr BlackFrame
        lda #0
        sta lRow
        lda #7
        jsr MarkLadders
        jsr BlackFrame
        lda #ROWS
        jsr MarkLadders
        jsr NextByte            ; after the map: Jack's tile, then up to four guards
        asl
        asl
        sta jackX
        jsr NextByte
        tax
        lda LineOf,x
        sta jackY
        ldx #0
.guard  stx lSave
        jsr NextByte
        ldx lSave
        cmp #$FF
        beq .last
        sta guardX,x            ; column * 4 + kind, which GuardSetUp takes out
        jsr NextByte
        ldx lSave
        sta guardLo,x
        sta guardHi,x
        tay
        lda LineOf,y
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
        lda #WAITMOVE           ; everybody waits for Jack's first move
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
LineOf  .byte 0,12,24,36,48,60,72,84,96,108,120,132,144,156

RowPage .byte 1,1,1,1,1,1,1,2,2,2,2,2,2,2

; Marks the ladder tiles, in rows lRow up to A-1, where a guard can step off to one side: the space
; there is open, and there is something in it or under it to hold him. Two halves, a frame each.
        subroutine
MarkLadders
        sta lByte
.row    lda #COLS-1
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
        inc lRow
        lda lRow
        cmp lByte
        bne .row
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

; Next 3 bits of the level -> A
        subroutine
NextTile
        lda #0
        ldx #3
.bit    dec lBits
        bpl .have
        pha
        stx lSave
        jsr NextByte
        sta lByte
        ldx lSave
        lda #7
        sta lBits
        pla
.have   asl lByte
        rol
        dex
        bne .bit
        rts

; The next byte of the level -> A
NextByte
        ldy lBank
        ldx #0
        jsr FarFetch
        inc ptr
        bne .same
        inc ptr+1
.same   rts

        include "art.inc"
