; The lower part of the title: three floors of the boilerworks, a different Stoker on his rounds on each. They walk here,
; not in guards.asm: no map is loaded yet. The top floor, with Jack and the hole, is in front.asm.
SCENELINES = 6*SPRH             ; six rows, without the blank line after each
WALK    = 112                   ; pixels from one end of a floor to the other
scArt   = ptr2
scCol   = tmp+2
; For each row three bytes, which the drawing pulls off the stack: his shape, his colours, and how to put him in place
; (HMP1 in the upper half, turns of the waiting loop in the lower)
scRow   = rowJump
scFrac  = rowJump+18            ; for each walker: fraction of a pixel,
scPhase = scFrac+3              ; and how far he is on his way there and back

dark    = scPhase+3             ; from this line of the scene on the lights are out ($FF: nowhere)
scMask  = dark+1
DIM     = $06                   ; leaves dark greys of all colours

        subroutine
ScFloor pla                     ; X counts the lines of the scene, Y those of the sprite
        sta scArt
        pla
        sta scCol
        pla
        sta HMP1
        and #$0F
        tay                     ; 73 when it comes from below
        sta WSYNC               ; the blank line. The background for the next one is set while it is black
        lda #0
        sta GRP1
        sta COLUPF              ; 8
        lda ScenePF1,x
        sta PF1
        lda ScenePF2,x
        sta.w PF2               ; 23
ScWait  dey
        bne ScWait
        samepage ScWait
        sta RESP1               ; 25 + 5 for each turn. Y is 0 now
        sta WSYNC
        sta HMOVE
        lda SceneCol,x
        and scMask              ; (from the line before)
        sta COLUPF              ; 13
        lda (scArt),y
        sta GRP1
        lda (scCol),y
        sta COLUP1              ; 29: he is never further left than that
        inx
        iny
.line   lda #$FF
        cpx dark
        bcc .lit
        lda #DIM
.lit    sta scMask
        lda (scArt),y
        sta WSYNC
        sta GRP1
        lda SceneCol,x
        and scMask
        sta COLUPF              ; 13
        lda ScenePF1,x
        sta PF1                 ; 20
        lda (scCol),y
        sta COLUP1              ; 28
        lda ScenePF2,x
        sta PF2                 ; 35
        inx
        iny
        cpy #SPRH
        bne .line               ; 43
        cpx #SCENELINES
        bne ScFloor             ; 48
        samepage ScFloor
        jmp SceneDone
        if * > $F600
        echo "the scene's drawing code is too long:", *
        err
        endif
; A Stoker who carries an ember glows in its colours, which are not the same in both places
        subroutine
GuardsReady
        jsr GuardSetUp
        lda #LAMP0
        ldy #BELLY0
        ldx PLACE
        beq .glow
        lda #LAMP1
        ldy #BELLY1
.glow   sta EmberCol-WP
        sta HotCol+SPRH-WP
        tya
        ldx #3
.belly  sta EmberCol+4-WP,x
        sta HotCol+SPRH+4-WP,x
        dex
        bpl .belly
        rts
        echo "bank 3 free before the tables:", $F600-*
        ds $F600-*,$EA          ; the tables must not cross a page
        include "scene.inc"
SceneDone
        sta WSYNC
        lda #0
        sta GRP1
        sta PF1
        sta PF2
        ldx saveS
        txs
        rts

; Carry set: draw
        subroutine
Scene   bcc .walk
        tsx
        stx saveS
        ldx #scRow-1
        txs
        ldx #0
        jmp ScFloor

; Carry clear: moves the three and works out what the drawing needs. Above the picture, about 600 cycles
.walk   ldx ptr+1               ; only the status bar: nothing to do
        bne .title
        rts
.title  bpl .hole
        ldx #6                  ; the title's first frame: everybody a step before his start at the left, and `dark` is $FF
        lda #$FF
.start  sta scFrac,x
        dex
        bpl .start
.hole   ldx #SPRH               ; Jack's hole in the top course keeps filling back in
        lda frame
        sec
        sbc #CLOSES
        bcc .open
        lsr
        lsr
        eor #$FF
        clc
        adc #SPRH
        tax
        bpl .open
        ldx #0
.open   stx ptr                 ; how many lines of it are open
        lda #>GuardArt
        sta scArt+1
        lda #>SceneTint
        sta scCol+1
        ldx #2
.walker lda scFrac,x
        clc
        adc SceneSpeed,x
        sta scFrac,x
        lda scPhase,x
        adc #0
        cmp #2*WALK
        bcc .on
        lda #0
.on     sta scPhase,x
        ldy SceneWho,x
        sty tmp+1
        ldy #0                  ; facing right
        cmp #WALK
        bcc .there
        eor #$FF                ; on the way back
        adc #2*WALK
        ldy #<(SceneTint+SPRH)
        cpx #0
        bne .noEmber
        sty tmp+1               ; the Hothead has found an ember
.noEmber
        ldy #22
.there  sta tmp                 ; how far from the left
        and #2
        beq .even
        tya
        clc
        adc #11
        tay
.even   tya
        clc
        adc #<GuardArt
        ldy SceneRow,x
        sta scRow,y
        lda tmp+1
        sta scRow+1,y
        lda tmp
        clc
        adc #16
        sty tmp
        ldy #$FF
        sec
.div    iny
        sbc #15
        bcs .div
        eor #7
        asl
        asl
        asl
        asl
        sty tmp+1
        ora tmp+1
        ldy tmp
        sta scRow+2,y
        lda #<SceneNone         ; nobody in the row of bricks under him: black, beside the picture
        sta scRow+3,y           ; (any shape will do)
        sta scRow+4,y
        lda #9
        sta scRow+5,y
        dex
        bpl .walker
        jmp FarStage
SceneSpeed .byte 97,72,53       ; as in the game: 77 is the ordinary Stoker
SceneWho .byte <SceneTint,<(SceneTint+2*SPRH),<(SceneTint+3*SPRH)
SceneRow .byte 0,6,12
